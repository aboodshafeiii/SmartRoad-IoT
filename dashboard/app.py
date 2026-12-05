"""
SmartRoad AIoT - Operations Dashboard
Author: Abd Alkareem Shafie
"""

import html
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.api_client import (
    APIError,
    get_health,
    get_overview,
    get_camera_history,
    get_road_history,
    get_risk_history,
    get_command_history,
)

from dashboard.camera_feed import render_camera_feed

from dashboard.styles import (
    apply_theme,
    RISK_COLORS,
)


st.set_page_config(
    page_title="SmartRoad AIoT",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ================= Sidebar =================

with st.sidebar:

    st.title("SmartRoad")
    st.caption("ROAD INTELLIGENCE PLATFORM")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Traffic Analytics",
            "Road Environment",
            "Risk Events",
            "Device Management",
        ],
    )

    st.divider()

    mode = "Dark" if st.context.theme.type == "dark" else "Light"

    st.caption(f"Appearance: {mode}")

    auto_refresh = st.toggle(
        "Live monitoring",
        value=True,
    )

    refresh_seconds = st.slider(
        "Refresh interval (seconds)",
        min_value=2,
        max_value=30,
        value=5,
    )

    history_limit = st.selectbox(
        "History records",
        [50, 100, 200, 500],
        index=1,
    )

    if st.button("Refresh now"):
        st.rerun()

    st.divider()

    st.caption("SmartRoad AIoT · v1.0")
    st.caption("Developed by Abd Alkareem Shafie")


theme = apply_theme(mode)

# Keep native Streamlit controls and alerts readable in both themes.
alert_colors = {
    "Light": ("#E5F0E4", "#244D35", "#FBF0D7", "#725016", "#E8EEE8", "#344B3C", "#F8E5E3", "#8A3636"),
    "Dark": ("#243D2C", "#D1E8CF", "#423820", "#F3D797", "#344037", "#DCE8D8", "#492C2C", "#FFD0CA"),
}[mode]
st.markdown(f"""
<style>
[data-testid="stAlertContainer"] {{ border-radius: 9px; }}
[data-testid="stAlertContainer"] p {{ color: inherit !important; }}
[data-testid="stAlertContainer"][kind="success"], [data-testid="stAlertContainer"][data-baseweb="notification"][kind="positive"] {{ background: {alert_colors[0]} !important; color: {alert_colors[1]} !important; }}
[data-testid="stAlertContainer"][kind="warning"] {{ background: {alert_colors[2]} !important; color: {alert_colors[3]} !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: {theme['surface']} !important; color: {theme['text']} !important; border-color: {theme['border']} !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] input {{ color: {theme['text']} !important; }}
</style>
""", unsafe_allow_html=True)


# ================= Helpers =================

def notice(message, kind="info"):
    pairs = {"success": 0, "warning": 2, "info": 4, "error": 6}
    i = pairs[kind]
    bg, fg = alert_colors[i:i + 2]
    st.markdown(
        f'<div role="status" style="background:{bg};color:{fg};'
        f'border-radius:8px;padding:12px 15px;margin:4px 0 8px;'
        f'font-size:14px;border:1px solid {theme["border"]};">'
        f'{html.escape(str(message))}</div>',
        unsafe_allow_html=True,
    )


def notice_success(message):
    notice(message, "success")

def notice_warning(message):
    notice(message, "warning")

def notice_info(message):
    notice(message, "info")

def notice_error(message):
    notice(message, "error")

def format_time(value):
    stamp = pd.to_datetime(value, errors="coerce", utc=True)
    if pd.isna(stamp):
        return "—"
    return stamp.strftime("%d %b %Y · %H:%M:%S UTC")


def display_value(value, suffix=""):

    if value is None:
        return "—"

    if isinstance(value, float):
        return f"{value:.1f}{suffix}"

    return f"{value}{suffix}"


def status_label(value):
    return "—" if value is None else ("ON" if value else "OFF")


def history_frame(records):

    if not records:
        return pd.DataFrame()

    df = pd.json_normalize(records)

    if "received_at" in df.columns:

        df["received_at"] = pd.to_datetime(
            df["received_at"],
            errors="coerce",
            utc=True,
        )

        df = df.dropna(subset=["received_at"]).sort_values("received_at")

    return df


def style_chart(fig):

    fig.update_layout(
        paper_bgcolor=theme["surface"],
        plot_bgcolor=theme["surface"],
        font=dict(color=theme["text"]),
        margin=dict(l=65, r=24, t=52, b=65),
        legend=dict(orientation="h", y=1.04, x=0, yanchor="bottom"),
        hovermode="x unified",
        legend_title_text="",
        height=340,
    )

    fig.update_xaxes(
        gridcolor=theme["border"],
        automargin=True,
        title_standoff=12,
    )

    fig.update_yaxes(
        gridcolor=theme["border"],
        automargin=True,
        title_standoff=12,
    )

    return fig


def line_chart(df, columns, labels):

    if df.empty or "received_at" not in df.columns:
        notice_info("No historical data available.")
        return

    available = [
        col for col in columns
        if col in df.columns
    ]

    if not available:
        notice_info("No measurements available.")
        return

    # Break lines after gaps longer than 30 seconds; never invent readings.
    plot_df = df[["received_at", *available]].copy()
    plot_df[available] = plot_df[available].apply(pd.to_numeric, errors="coerce")
    gap_rows = []
    times = plot_df["received_at"].tolist()
    for previous, current in zip(times, times[1:]):
        if (current - previous).total_seconds() > 30:
            gap_rows.append({"received_at": previous + (current - previous) / 2,
                             **{col: float("nan") for col in available}})
    if gap_rows:
        plot_df = pd.concat([plot_df, pd.DataFrame(gap_rows)], ignore_index=True).sort_values("received_at")

    fig = px.line(
        plot_df,
        x="received_at",
        y=available,
        markers=True,
        labels={
            "received_at": "Time (UTC)",
            "value": "Measurement",
            **labels,
        },
        color_discrete_sequence=[
            theme["primary"],
            theme["accent"],
            "#C77835",
            "#B94B4B",
        ],
    )

    fig.for_each_trace(
        lambda trace: trace.update(
            name=labels.get(trace.name, trace.name),
            connectgaps=False,
            marker=dict(size=4),
            line=dict(width=2)
        )
    )

    if all(col in {"sensors.visibility_percent", "sensors.humidity_percent", "sensors.rain_percent"} for col in available):
        fig.update_yaxes(range=[0, 100], ticksuffix="%", title_text="Percent")
    elif all(col in {"vehicle_count", "pedestrian_count", "total_objects"} for col in available):
        fig.update_yaxes(rangemode="tozero", dtick=1, title_text="Count")
    elif available == ["sensors.temperature_c"]:
        fig.update_yaxes(title_text="Temperature (°C)")
    elif available == ["sensors.distance_cm"]:
        fig.update_yaxes(rangemode="tozero", title_text="Distance (cm)")
    fig.update_xaxes(tickformat="%H:%M:%S", title_text="Time (UTC)", nticks=5)
    st.plotly_chart(
        style_chart(fig),
        width="stretch",
        theme=None,
    )


def risk_panel(risk):

    level = risk.get("risk_level", "UNKNOWN")

    color = RISK_COLORS.get(
        level,
        RISK_COLORS["UNKNOWN"],
    )

    if mode == "Dark":
        color = {"LOW": "#B4D4A8", "MODERATE": "#E5C978", "HIGH": "#F0A86C", "CRITICAL": "#F2A09B", "UNKNOWN": "#BCC2B8"}.get(level, "#BCC2B8")

    st.markdown(
        f"""
        <div style="
            background:{theme['surface']};
            border:1px solid {theme['border']};
            border-left:6px solid {color};
            padding:22px;
            border-radius:12px;
            margin-bottom:18px;
        ">
            <div style="
                color:{theme['muted']};
                font-size:13px;
                letter-spacing:1px;
            ">
                CENTRAL RISK ASSESSMENT
            </div>
            <div style="
                color:{color};
                font-size:34px;
                font-weight:700;
            ">
                {html.escape(str(level))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for reason in risk.get("reasons") or []:
        st.write(f"• {reason}")

    if not risk.get("data_complete"):
        notice_warning(
            "Assessment based on incomplete "
            "or unavailable telemetry."
        )


def device_cards(devices):

    if not devices:
        notice_info("No registered devices.")
        return

    cols = st.columns(2)

    for index, device in enumerate(devices):

        online = device.get("status") == "online"

        with cols[index % 2]:

            with st.container(border=True):

                st.subheader(
                    device.get("device_id", "Unknown")
                )

                if online:
                    notice_success("Online")
                else:
                    notice_warning("Offline")

                st.caption(
                    f"Updated: "
                    f"{format_time(device.get('updated_at'))}"
                )


def camera_metrics(camera, available):

    values = camera if available else {}

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Vehicles",
        display_value(values.get("vehicle_count")),
    )

    c2.metric(
        "Pedestrians",
        display_value(values.get("pedestrian_count")),
    )

    c3.metric(
        "Detected objects",
        display_value(values.get("total_objects")),
    )


def road_metrics(road, available):

    sensors = (
        road.get("sensors", {}) if available else {}
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Temperature",
        display_value(
            sensors.get("temperature_c"), " °C"
        ),
    )

    c2.metric(
        "Humidity",
        display_value(
            sensors.get("humidity_percent"), "%"
        ),
    )

    c3.metric(
        "Visibility",
        display_value(
            sensors.get("visibility_percent"), "%"
        ),
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Obstacle distance",
        display_value(
            sensors.get("distance_cm"), " cm"
        ),
    )

    c5.metric(
        "Rain intensity",
        display_value(
            sensors.get("rain_percent"), "%"
        ),
    )

    c6.metric(
        "Ambient light",
        display_value(
            sensors.get("light_raw")
        ),
    )


# ================= Main Dashboard =================

@st.fragment(
    run_every=refresh_seconds if auto_refresh else None
)
def render_dashboard():

    try:

        health = get_health()
        overview = get_overview()

        camera = overview.get("camera") or {}
        road = overview.get("road") or {}
        risk = overview.get("risk") or {}
        devices = overview.get("devices") or []

        statuses = {
            d.get("device_id"): d.get("status")
            for d in devices
        }

        camera_available = (
            bool(risk.get("camera_available"))
            and statuses.get(
                camera.get("device_id")
            ) == "online"
        )

        road_available = (
            bool(risk.get("road_available"))
            and statuses.get(
                road.get("device_id")
            ) == "online"
        )

        if not camera_available or not road_available:
            risk = dict(risk)
            risk["data_complete"] = False

        if not camera_available and not road_available:
            risk["risk_level"] = "UNKNOWN"

        header, connection = st.columns([4, 1])

        with header:

            st.title(page)

            st.caption(
                "SmartRoad AIoT | Intelligent "
                "Road Monitoring System"
            )

        with connection:

            if (
                health.get("api") == "online"
                and health.get("database") == "connected"
            ):
                notice_success("API & database connected")
            else:
                notice_warning("Connection issue")

            st.caption(
                datetime.now(timezone.utc).strftime(
                    "%H:%M:%S UTC"
                )
            )

        st.divider()

        # ================= Overview =================

        if page == "Overview":

            risk_panel(risk)

            st.subheader("Traffic overview")
            st.caption("Live camera readings" if camera_available else "Live camera data unavailable · see history below")

            camera_metrics(
                camera,
                camera_available,
            )

            st.subheader("Road conditions")
            st.caption("Live road sensor readings" if road_available else "Live road data unavailable · see history below")

            road_metrics(
                road,
                road_available,
            )

            st.divider()

            left, right = st.columns(2)

            with left:

                st.subheader("Traffic activity")
                st.caption("Historical readings · gaps indicate missing samples")

                df = history_frame(
                    get_camera_history(history_limit)
                )

                line_chart(
                    df,
                    ["vehicle_count", "pedestrian_count"],
                    {
                        "vehicle_count": "Vehicles",
                        "pedestrian_count": "Pedestrians",
                    },
                )

            with right:

                st.subheader("Road visibility")
                st.caption("Historical readings · 0–100%")

                df = history_frame(
                    get_road_history(history_limit)
                )

                line_chart(
                    df,
                    ["sensors.visibility_percent"],
                    {
                        "sensors.visibility_percent":
                        "Visibility (%)",
                    },
                )

            st.subheader("Device status")

            device_cards(devices)

        # ================= Traffic =================

        elif page == "Traffic Analytics":

            camera_metrics(
                camera,
                camera_available,
            )

            if not camera_available:
                notice_warning(
                    "Live camera telemetry is unavailable. "
                    "Historical data remains accessible."
                )

            df = history_frame(
                get_camera_history(history_limit)
            )

            st.subheader("Traffic activity")

            line_chart(
                df,
                [
                    "vehicle_count",
                    "pedestrian_count",
                    "total_objects",
                ],
                {
                    "vehicle_count": "Vehicles",
                    "pedestrian_count": "Pedestrians",
                    "total_objects": "Total objects",
                },
            )

            left, right = st.columns(2)

            distributions = [
                (
                    left,
                    "Vehicle classification",
                    camera.get("class_counts") or {},
                ),
                (
                    right,
                    "Vehicle size distribution",
                    camera.get("size_counts") or {},
                ),
            ]

            for column, title, values in distributions:

                with column:

                    st.subheader(title)

                    if not camera_available:
                        st.caption("Last recorded snapshot")

                    if title == "Vehicle classification":
                        values = {
                            k: v for k, v in values.items()
                            if k != "human"
                        }

                    if values and sum(values.values()) > 0:

                        fig = px.bar(
                            x=list(values.keys()),
                            y=list(values.values()),
                            labels={
                                "x": "Category",
                                "y": "Count",
                            },
                            color_discrete_sequence=[
                                theme["primary"]
                            ],
                        )

                        st.plotly_chart(
                            style_chart(fig),
                            width="stretch",
                            theme=None,
                        )

                    else:
                        notice_info("No detections available.")

            st.subheader("Historical records")

            st.dataframe(
                df,
                width="stretch",
                hide_index=True,
            )

        # ================= Environment =================

        elif page == "Road Environment":

            road_metrics(
                road,
                road_available,
            )

            if not road_available:
                notice_warning(
                    "Live road telemetry is unavailable."
                )

            analysis = road.get("analysis") or {}
            actuators = road.get("actuators") or {}

            st.subheader("Road safety indicators")

            indicators = {
                "Obstacle detected":
                    analysis.get("obstacle_detected"),
                "Darkness detected":
                    analysis.get("darkness_detected"),
                "Fog simulation":
                    analysis.get("fog_simulated"),
                "Estimated slip risk":
                    analysis.get("slip_risk_estimated"),
            }

            cols = st.columns(2)

            for index, (label, active) in enumerate(
                indicators.items()
            ):

                with cols[index % 2]:

                    if active is None or not road_available:
                        notice_info(f"{label}: Unavailable")
                    elif active:
                        notice_warning(f"{label}: Active")
                    else:
                        notice_success(f"{label}: Clear")

            st.subheader("Actuators")

            c1, c2 = st.columns(2)

            c1.metric(
                "Streetlight",
                status_label(actuators.get("streetlight"))
                if road_available
                else "—",
            )

            c2.metric(
                "Warning light",
                actuators.get("warning_light", "—")
                if road_available
                else "—",
            )

            df = history_frame(
                get_road_history(history_limit)
            )

            st.subheader("Environmental history")

            line_chart(
                df,
                ["sensors.temperature_c"],
                {
                    "sensors.temperature_c":
                    "Temperature (°C)"
                },
            )

            line_chart(
                df,
                [
                    "sensors.humidity_percent",
                    "sensors.rain_percent",
                    "sensors.visibility_percent",
                ],
                {
                    "sensors.humidity_percent": "Humidity (%)",
                    "sensors.rain_percent": "Rain (%)",
                    "sensors.visibility_percent": "Visibility (%)",
                },
            )

            line_chart(
                df,
                ["sensors.distance_cm"],
                {
                    "sensors.distance_cm": "Distance (cm)"
                },
            )

        # ================= Risk Events =================

        elif page == "Risk Events":

            risk_panel(risk)

            df = history_frame(
                get_risk_history(history_limit)
            )

            if not df.empty and "risk_level" in df.columns:

                counts = (
                    df["risk_level"]
                    .value_counts()
                    .rename_axis("Risk")
                    .reset_index(name="Events")
                )

                fig = px.bar(
                    counts,
                    x="Risk",
                    y="Events",
                    color="Risk",
                    color_discrete_map=RISK_COLORS,
                    category_orders={
                        "Risk": [
                            "LOW",
                            "MODERATE",
                            "HIGH",
                            "CRITICAL",
                            "UNKNOWN",
                        ]
                    },
                )

                st.plotly_chart(
                    style_chart(fig),
                    width="stretch",
                    theme=None,
                )

                st.subheader("Risk event history")

                st.dataframe(
                    df.sort_values(
                        "received_at",
                        ascending=False,
                    ),
                    width="stretch",
                    hide_index=True,
                )

                st.download_button(
                    "Export risk events",
                    df.to_csv(index=False),
                    file_name="smartroad_risk_events.csv",
                    mime="text/csv",
                )

            else:
                notice_info("No risk events recorded.")

        # ================= Devices =================

        elif page == "Device Management":

            device_cards(devices)

            st.subheader("Device information")

            if devices:
                st.dataframe(
                    pd.json_normalize(devices),
                    width="stretch",
                    hide_index=True,
                )

            st.subheader("Command history")

            commands = get_command_history()

            if commands:
                st.dataframe(
                    pd.json_normalize(commands),
                    width="stretch",
                    hide_index=True,
                )
            else:
                notice_info("No command responses recorded.")

        st.divider()

        st.caption(
            "SmartRoad AIoT · Monitoring and Decision Support"
        )

    except APIError:

        notice_error(
            "Unable to connect to SmartRoad API. "
            "Make sure the backend API is running "
            "on port 8000."
        )


if page == "Traffic Analytics":
    render_camera_feed()

render_dashboard()
