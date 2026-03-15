import time
import streamlit as st
import plotly.graph_objects as go
from PIL import Image
from src import load_dataset, process_events, add_pixel_coordinates


st.title("LILA Player Journey Visualization")


# -----------------------------
# DATA LOADING
# -----------------------------
@st.cache_data
def load_data():
    df = load_dataset()
    df = process_events(df)
    df = add_pixel_coordinates(df)
    return df


# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
def sidebar_filters(df):
    st.sidebar.header("Filters")

    heatmap_mode = st.sidebar.selectbox(
        "Heatmap Mode", ["None", "Player Traffic", "Kill Zones", "Death Zones"]
    )
    map_selected = st.sidebar.selectbox("Select Map", df["map_id"].unique())
    map_df = df[df["map_id"] == map_selected]
    match_selected = st.sidebar.selectbox("Select Match", map_df["match_id"].unique())
    match_df = map_df[map_df["match_id"] == match_selected]

    # compute match_time (milliseconds since match start) but DO NOT filter here
    match_start = match_df["ts"].min()
    match_df = match_df.copy()
    match_df["match_time"] = (match_df["ts"] - match_start).dt.total_seconds() * 1000

    max_time = float(match_df["match_time"].max())

    if max_time <= 1:
        time_selected = max_time
        st.sidebar.write(f"Match duration: {max_time: .1f} ms")
    else:
        if "replay_time" not in st.session_state:
            st.session_state.replay_time = 0.0

        time_selected = st.sidebar.slider(
            "Match Timeline (seconds)",
            min_value=0.0,
            max_value=max_time,
            value=st.session_state.replay_time,
            step=max_time / 100,
        )

    st.sidebar.write(f"Current Time: {time_selected:.1f} ms")
    # Playback controls
    col1, col2 = st.sidebar.columns(2)

    if "playing" not in st.session_state:
        st.session_state.playing = False

    if col1.button("▶ Play"):
        st.session_state.playing = True

    if col2.button("⏸ Pause"):
        st.session_state.playing = False
    # IMPORTANT: return the full match_df (unfiltered) AND the time_selected
    return map_selected, match_df, time_selected, heatmap_mode, st.session_state.playing


# -----------------------------
# HEATMAP OVERLAY
# -----------------------------
def add_heatmap(fig, movement_df, event_df, heatmap_mode):

    # ----- PLAYER TRAFFIC -----
    if heatmap_mode == "Player Traffic":

        if movement_df.empty:
            return

        fig.add_trace(
            go.Histogram2d(
                x=movement_df["pixel_x"],
                y=movement_df["pixel_y"],
                xbins=dict(start=0, end=1024, size=25),
                ybins=dict(start=0, end=1024, size=25),
                colorscale="Turbo",
                opacity=0.45,
                showscale=False,
                hoverinfo="skip",
                name="Traffic Heatmap",
            )
        )

    # ----- KILL ZONES -----
    elif heatmap_mode == "Kill Zones":

        kills = event_df[event_df["event"].isin(["Kill", "BotKill"])]

        if kills.empty:
            return

        fig.add_trace(
            go.Histogram2d(
                x=kills["pixel_x"],
                y=kills["pixel_y"],
                xbins=dict(start=0, end=1024, size=30),
                ybins=dict(start=0, end=1024, size=30),
                colorscale="Reds",
                opacity=0.55,
                showscale=False,
                hoverinfo="skip",
                name="Kill Heatmap",
            )
        )

    # ----- DEATH ZONES -----
    elif heatmap_mode == "Death Zones":

        deaths = event_df[
            event_df["event"].isin(["Killed", "BotKilled", "KilledByStorm"])
        ]

        if deaths.empty:
            return

        fig.add_trace(
            go.Histogram2d(
                x=deaths["pixel_x"],
                y=deaths["pixel_y"],
                xbins=dict(start=0, end=1024, size=30),
                ybins=dict(start=0, end=1024, size=30),
                colorscale="Blues",
                opacity=0.55,
                showscale=False,
                hoverinfo="skip",
                name="Death Heatmap",
            )
        )


# -----------------------------
# MINIMAP LOADING
# -----------------------------
def load_minimap(map_selected):

    MINIMAP_PATHS = {
        "AmbroseValley": "minimaps/AmbroseValley_Minimap.png",
        "GrandRift": "minimaps/GrandRift_Minimap.png",
        "Lockdown": "minimaps/Lockdown_Minimap.jpg",
    }

    minimap_path = MINIMAP_PATHS.get(map_selected)

    if minimap_path:
        minimap = Image.open(minimap_path)
    else:
        st.error("Minimap not found for selected map")
        st.stop()

    return minimap


# -----------------------------
# PREPARE DATA
# -----------------------------
def prepare_data(match_df, time_selected):
    # movement events up to current time
    movement_df = match_df[
        (match_df["event"].isin(["Position", "BotPosition"]))
        & (match_df["match_time"] <= time_selected)
    ].copy()

    movement_df = movement_df.sort_values("ts", kind="stable")

    if movement_df.empty:
        st.warning("No movement data available for this match/time window.")

    # event rows up to current time
    event_df = match_df[
        (
            match_df["event"].isin(
                ["Kill", "Killed", "BotKill", "BotKilled", "Loot", "KilledByStorm"]
            )
        )
        & (match_df["match_time"] <= time_selected)
    ].copy()

    return movement_df, event_df


# -----------------------------
# DEBUG INFO
# -----------------------------
def debug_info(match_df, movement_df, event_df):

    st.write("Events in this match:", match_df["event"].unique())
    st.write("Movement events count:", len(movement_df))
    st.write("Total rows in match:", len(match_df))
    st.write("Movement rows:", len(movement_df))
    st.write("Event rows:", len(event_df))


# -----------------------------
# PLOT PLAYER MOVEMENTS
# -----------------------------
def add_player_movements(fig, movement_df):

    legend_added = {"Human": False, "Bot": False}

    for player_id, player_df in movement_df.groupby("user_id"):

        is_bot = player_df["is_bot"].iloc[0]

        color = "red" if is_bot else "cyan"
        label = "Bot" if is_bot else "Human"

        fig.add_trace(
            go.Scatter(
                x=player_df["pixel_x"],
                y=player_df["pixel_y"],
                mode="lines+markers",
                line=dict(color=color, width=2),
                marker=dict(size=4),
                name=label,
                showlegend=not legend_added[label],
            )
        )

        legend_added[label] = True


# -----------------------------
# PLOT EVENTS
# -----------------------------
def add_events(fig, event_df):

    EVENT_STYLES = {
        "Kill": {"color": "red", "symbol": "x", "size": 10},
        "BotKill": {"color": "red", "symbol": "x", "size": 10},
        "Killed": {"color": "white", "symbol": "circle-open", "size": 9},
        "BotKilled": {"color": "white", "symbol": "circle-open", "size": 9},
        "Loot": {"color": "yellow", "symbol": "diamond", "size": 8},
        "KilledByStorm": {"color": "purple", "symbol": "triangle-up", "size": 11},
    }

    for event_type, event_data in event_df.groupby("event"):

        style = EVENT_STYLES.get(event_type)

        if style is None:
            continue

        fig.add_trace(
            go.Scatter(
                x=event_data["pixel_x"],
                y=event_data["pixel_y"],
                mode="markers",
                marker=dict(
                    color=style["color"],
                    size=style["size"],
                    symbol=style["symbol"],
                ),
                name=event_type,
            )
        )


# -----------------------------
# CREATE FIGURE
# -----------------------------
def create_figure(minimap, movement_df, event_df, heatmap_mode):

    fig = go.Figure()

    fig.add_layout_image(
        dict(
            source=minimap,
            xref="x",
            yref="y",
            x=0,
            y=0,
            sizex=1024,
            sizey=1024,
            sizing="stretch",
            layer="below",
        )
    )

    # Heatmap first
    add_heatmap(fig, movement_df, event_df, heatmap_mode)

    # Player paths
    add_player_movements(fig, movement_df)

    # Event markers
    add_events(fig, event_df)

    fig.update_xaxes(range=[0, 1024], showgrid=False, visible=False)

    fig.update_yaxes(
        range=[1024, 0],
        showgrid=False,
        scaleanchor="x",
        scaleratio=1,
        visible=False,
    )

    fig.update_layout(
        height=800,
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(x=1.02, y=1, bgcolor="rgba(0,0,0,0.5)"),
        barmode="overlay",
    )

    return fig


# -----------------------------
# MAIN APP
# -----------------------------
df = load_data()

map_selected, match_df, time_selected, heatmap_mode, playing = sidebar_filters(df)

minimap = load_minimap(map_selected)

# Store replay time in session state
max_time = match_df["match_time"].max()

if (
    "active_match_id" not in st.session_state
    or st.session_state.active_match_id != match_df["match_id"].iloc[0]
):
    st.session_state.active_match_id = match_df["match_id"].iloc[0]
    st.session_state.replay_time = 0.0
    st.session_state.playing = False

if not playing:
    st.session_state.replay_time = time_selected

if playing:
    step = max_time / 200
    st.session_state.replay_time += step

    if st.session_state.replay_time >= max_time:
        st.session_state.replay_time = max_time
        st.session_state.playing = False

    time.sleep(0.05)
    st.rerun()

current_time = min(st.session_state.replay_time, max_time)

# Filter data using updated time
movement_df, event_df = prepare_data(match_df, current_time)

st.caption(f"Replay Time: {current_time:.2f} ms")

fig = create_figure(minimap, movement_df, event_df, heatmap_mode)

st.plotly_chart(fig, width="stretch")
