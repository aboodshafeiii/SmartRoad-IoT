"""SmartRoad AIoT - Local browser camera preview.
Author: Abd Alkareem Shafie
"""
import subprocess
import sys
import threading
from pathlib import Path
from uuid import uuid4

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
VIDEO_DIR = ROOT / "samples" / "videos"
RUNS = ROOT / "data" / "camera_feed"


class CameraWorker:
    def __init__(self):
        self.lock = threading.Lock()
        self.process = None
        self.run_dir = None
        self.source = None
        self.stopping = False

    def running(self):
        return self.process is not None and self.process.poll() is None

    def start(self, source, uploaded):
        with self.lock:
            if self.running():
                return False
            self.run_dir = RUNS / uuid4().hex
            self.run_dir.mkdir(parents=True)
            if uploaded is not None:
                # Never use a client-supplied directory path.
                name = Path(uploaded.name.replace(chr(92), "/")).name
                source = self.run_dir / name
                source.write_bytes(uploaded.getbuffer())
            self.source = source
            self.stopping = False
            with (self.run_dir / "worker.log").open("wb") as log:
                self.process = subprocess.Popen(
                    [sys.executable, "-u", "-m", "edge.pipeline",
                     "--source", str(source), "--mqtt",
                     "--telemetry-interval", "1", "--web-feed", str(self.run_dir)],
                    cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            return True

    def stop(self):
        with self.lock:
            if self.running():
                (self.run_dir / "stop").touch()
                self.stopping = True


@st.cache_resource
def camera_worker():
    return CameraWorker()


@st.fragment(run_every=1)
def render_camera_feed():
    worker = camera_worker()
    st.subheader("AI Camera Feed")
    st.caption("Annotated preview during recorded-video processing. MQTT telemetry continues independently.")
    videos = sorted(p for p in VIDEO_DIR.glob("*") if p.is_file() and p.suffix.lower() in {".mp4", ".avi", ".mov", ".mkv"})
    selected = st.selectbox("Local test video", [None, *videos], format_func=lambda p: p.name if p else "Select a video", key="camera_video")
    uploaded = st.file_uploader("Or upload a video", type=["mp4", "avi", "mov", "mkv"], key="camera_upload")
    running = worker.running()
    left, right = st.columns(2)
    if left.button("Start analysis", disabled=running or (selected is None and uploaded is None), key="camera_start"):
        try:
            worker.start(selected, uploaded)
        except (OSError, ValueError) as exc:
            st.error(f"Could not start analysis: {exc}")
        else:
            st.rerun(scope="fragment")
    if right.button("Stop analysis", disabled=not running or worker.stopping, key="camera_stop"):
        worker.stop()
        st.rerun(scope="fragment")
    if worker.run_dir is None:
        st.info("Select a traffic video to begin.")
        return
    if running:
        st.info("Stopping analysis…" if worker.stopping else "Processing video · live annotated preview")
    elif worker.process is not None:
        if worker.process.returncode == 0:
            st.success("Analysis stopped." if worker.stopping else "Analysis completed.")
        else:
            st.error("Analysis failed. See the worker log below.")
    frame = worker.run_dir / "frame.jpg"
    if frame.is_file():
        try:
            st.image(frame.read_bytes(), width="stretch")
        except OSError:
            st.caption("Waiting for next frame…")
    elif running:
        st.caption("Loading AI models and waiting for first frame…")
    if worker.source is not None and not running and worker.process is not None and worker.process.returncode == 0:
        output = ROOT / "data" / "outputs" / f"{worker.source.stem}_tracked.mp4"
        if output.is_file():
            st.caption(f"Processed video saved locally: {output.relative_to(ROOT)}")
    log = worker.run_dir / "worker.log"
    if log.is_file():
        with st.expander("Processing log"):
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 8000))
                st.code(stream.read().decode("utf-8", errors="replace"), language="text")
    st.divider()
