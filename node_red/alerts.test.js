// Run the exported Function nodes with an in-memory context and a controlled UTC clock.
const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const flow = require("./flows.json");

const now = Date.parse("2026-12-05T18:04:42Z");
function monitor(clock = () => now) {
    const functions = {};
    for (const n of flow.filter(n => n.type === "function")) {
        const state = new Map();
        functions[n.name] = vm.runInNewContext("(msg) => {" + n.func + "}", {
            context: {get: k => state.get(k), set: (k,v) => state.set(k,v)},
            node: {status() {}}, Date: class extends Date { static now() { return clock(); } }
        });
    }
    return (payload, statusCode = 200) => {
        const [valid, api] = functions["API status"]({payload, statusCode});
        const alerts = [api];
        if (valid) {
            const [next, devices] = functions["Device status"](valid);
            alerts.push(...devices, functions["Risk changes"](next));
        }
        return alerts.filter(Boolean).map(m => m.payload);
    };
}

function snapshot(risk_level = "LOW") {
    const received_at = "2026-12-05T18:04:41.000000";
    return {
        road: {device_id:"ROAD-01", received_at},
        camera: {device_id:"CAM-01", received_at},
        risk: {risk_level, road_available:true, camera_available:true},
        devices: []
    };
}

test("HIGH and CRITICAL alert once each, MODERATE does not clear, LOW clears once", () => {
    const poll = monitor();
    for (const level of ["LOW","HIGH","CRITICAL","MODERATE","LOW"]) {
        const result = poll(snapshot(level));
        if (level === "HIGH" || level === "CRITICAL") assert.deepEqual(result, ["RISK " + level + " | road and camera"]);
        if (level === "MODERATE") assert.deepEqual(result, []);
        assert.deepEqual(poll(snapshot(level)), []);
    }
    assert.equal(poll(snapshot("HIGH")).length, 1);
    assert.deepEqual(poll(snapshot()), ["RISK RECOVERED | LOW | road and camera"]);
});

test("a missing camera cannot clear a combined incident", () => {
    const poll = monitor();
    poll(snapshot("CRITICAL"));
    const partial = snapshot();
    partial.camera = null;
    partial.risk.camera_available = false;
    assert.deepEqual(poll(partial), ["CAM-01 | telemetry unavailable or stale"]);
    assert.deepEqual(poll(partial), []);
    assert.deepEqual(poll(snapshot()), ["CAM-01 | telemetry recovered","RISK RECOVERED | LOW | road and camera"]);
});

test("road-only recovery stays explicitly scoped", () => {
    const poll = monitor();
    const data = snapshot("CRITICAL");
    data.risk.camera_available = false;
    assert.deepEqual(poll(data), ["CAM-01 | telemetry unavailable or stale","RISK CRITICAL | road only"]);
    data.risk.risk_level = "LOW";
    assert.deepEqual(poll(data), ["RISK RECOVERED | LOW | road only"]);
});

test("API errors freeze device and risk state until a valid response", () => {
    const poll = monitor();
    poll(snapshot("HIGH"));
    assert.deepEqual(poll(null, "ECONNREFUSED"), ["API FAILURE | connection failed or timed out"]);
    assert.deepEqual(poll({}, 503), []);
    assert.deepEqual(poll({}), []);
    assert.deepEqual(poll(snapshot("HIGH")), ["API RECOVERED | valid overview"]);
    assert.deepEqual(poll(snapshot("HIGH")), []);
    assert.deepEqual(poll(snapshot("invalid")), ["API FAILURE | invalid overview"]);
});

test("missing assessment and UNKNOWN never clear risk", () => {
    const poll = monitor();
    poll(snapshot("HIGH"));
    assert.equal(poll({...snapshot(), risk:null}).length, 3);
    assert.ok(poll(snapshot("UNKNOWN")).every(m => !m.includes("RISK RECOVERED")));
    assert.deepEqual(poll(snapshot("HIGH")), []);
    assert.equal(poll(snapshot()).length, 1);
});

test("30 s is fresh, older, future and missing timestamps are unavailable", () => {
    const poll = monitor();
    const data = snapshot();
    data.road.received_at = "2026-12-05T18:04:12";
    assert.deepEqual(poll(data), []);
    data.road.received_at = "2026-12-05T18:04:11.999Z";
    assert.deepEqual(poll(data), ["ROAD-01 | telemetry unavailable or stale","RISK UNKNOWN | assessment unavailable"]);
    for (const value of [null, "bad", "2026-12-05T18:04:43+00:00"]) {
        data.road.received_at = value;
        assert.deepEqual(poll(data), []);
    }
    assert.deepEqual(poll(snapshot()), ["ROAD-01 | telemetry recovered"]);
});

test("offline takes effect immediately and newer telemetry can supersede it", () => {
    const poll = monitor();
    const data = snapshot();
    data.devices.push({device_id:"ROAD-01",status:"offline",updated_at:"2026-12-05T18:04:41.500"});
    assert.match(poll(data)[0], /ROAD-01 .*unavailable/);
    assert.deepEqual(poll(data), []);
    data.road.received_at = "2026-12-05T18:04:42Z";
    assert.deepEqual(poll(data), ["ROAD-01 | telemetry recovered"]);
});

if (process.argv.includes("--replay")) {
    test("replay the December 5 Wokwi obstacle and telemetry gap from FastAPI", async t => {
        async function history(source) {
            const res = await fetch("http://127.0.0.1:8000/api/" + source + "/history?limit=1000");
            assert.equal(res.status, 200);
            return res.json();
        }
        const [roads, risks] = await Promise.all([history("road"), history("risk")]);
        const start = Date.parse("2026-12-05T18:04:10Z");
        let time = start;
        const poll = monitor(() => time);
        const latest = rows => rows.find(row => Date.parse(row.received_at + "Z") <= time);
        if (!latest(roads) || !latest(risks)) return t.skip("December 5 records outside history window");
        const alerts = [];
        let critical = 0;
        for (let i = 0; i < 23; i++, time += 5000) {
            const road = latest(roads);
            const risk = latest(risks);
            assert.equal(road.source_type, "wokwi_simulation");
            assert.equal(risk.camera_available, false);
            if (risk.risk_level === "CRITICAL") critical++;
            // The API has no device-status history. Use the recorded availability flags.
            const changes = poll({road, risk, camera:null, devices:[]});
            for (const line of changes) t.diagnostic(new Date(time).toISOString() + " | " + line);
            alerts.push(...changes);
        }
        assert.equal(critical, 3);
        assert.deepEqual(alerts, [
            "CAM-01 | telemetry unavailable or stale",
            "RISK CRITICAL | road only",
            "RISK RECOVERED | LOW | road only",
            "ROAD-01 | telemetry unavailable or stale",
            "RISK UNKNOWN | assessment unavailable",
            "ROAD-01 | telemetry recovered"
        ]);
    });
}
