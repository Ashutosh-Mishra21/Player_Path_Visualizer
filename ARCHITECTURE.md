# Architecture – Player Journey Visualization Tool

## Overview

This tool converts raw gameplay telemetry into an interactive visualization that allows level designers to explore player behavior in **LILA BLACK** maps.
The system ingests raw Parquet event files, processes player movement and combat events, maps them onto the in-game minimap coordinate system, and renders them in a browser-based interactive dashboard.

The primary goal is to help designers answer questions like:

- Where do players move most frequently?
- Where do fights occur?
- Where do players die or loot items?
- How does a match evolve over time?

---

# Tech Stack

| Layer           | Technology               | Reason                                       |
| --------------- | ------------------------ | -------------------------------------------- |
| Frontend UI     | Streamlit                | Rapid development and interactive data apps  |
| Visualization   | Plotly                   | High-performance interactive plots           |
| Data Processing | Pandas + PyArrow         | Efficient handling of Parquet telemetry data |
| Image Handling  | Pillow                   | Loading minimap textures                     |
| Hosting         | Streamlit Cloud / Render | Simple deployment with public URL            |

This stack prioritizes **speed of iteration**, allowing a working visualization pipeline within hours rather than days.

---

# System Architecture

```
Parquet Event Files
        ↓
Data Loader (PyArrow / Pandas)
        ↓
Event Processing
  - decode event bytes
  - classify bots vs humans
  - reconstruct match timelines
        ↓
Coordinate Mapper
  world coordinates → minimap pixels
        ↓
Visualization Engine
  - player path rendering
  - event markers
  - heatmaps
  - timeline playback
        ↓
Interactive UI (Streamlit)
```

---

# Data Pipeline

### 1. Data Ingestion

The system loads raw telemetry files stored in Apache Parquet format.

Each file represents **one player's events within a single match**.

Key fields used:

| Field    | Purpose                |
| -------- | ---------------------- |
| user_id  | identify player/bot    |
| match_id | reconstruct matches    |
| x,z      | world position         |
| ts       | event timestamp        |
| event    | type of gameplay event |

---

### 2. Event Processing

Several transformations are applied:

- **Decode event bytes → string**
- **Sort events by timestamp**
- **Detect bots vs humans**

Bot detection rule:

```
user_id numeric → bot
user_id UUID → human player
```

---

### 3. Coordinate Mapping

Gameplay events are recorded in **3D world coordinates**, but the visualization uses a **2D minimap projection**.

Conversion steps:

```
u = (x - origin_x) / scale
v = (z - origin_z) / scale

pixel_x = u * 1024
pixel_y = (1 - v) * 1024
```

Each map has unique parameters:

| Map           | Scale | Origin      |
| ------------- | ----- | ----------- |
| AmbroseValley | 900   | (-370,-473) |
| GrandRift     | 581   | (-290,-290) |
| Lockdown      | 1000  | (-500,-500) |

---

### 4. Visualization Layer

The tool renders multiple layers:

**Base Layer**

- Minimap image

**Player Layer**

- Player movement paths
- Bots vs humans colored differently

**Event Layer**

- Kill markers
- Death markers
- Loot pickups
- Storm deaths

**Heatmap Layer**

- Player traffic
- Kill hotspots
- Death clusters

**Timeline Layer**

- Interactive slider
- Replay playback

---

# Interactive Features

| Feature              | Description                      |
| -------------------- | -------------------------------- |
| Map filter           | analyze behavior on specific map |
| Match filter         | view individual match timeline   |
| Timeline replay      | watch match events unfold        |
| Player path tracking | visualize navigation routes      |
| Event markers        | identify fights and loot areas   |
| Heatmaps             | detect hotspots and dead zones   |

---

# Design Decisions

### Why Streamlit?

Streamlit allows rapid prototyping of interactive data applications while keeping everything in Python.

### Why Plotly?

Plotly enables layered visualizations (heatmaps + paths + markers) with strong performance.

### Why Parquet?

The dataset is already stored in Parquet, making it efficient to load with PyArrow/Pandas.

---

# Trade-offs

| Trade-off     | Decision                   | Reason                 |
| ------------- | -------------------------- | ---------------------- |
| Web framework | Streamlit instead of React | Faster development     |
| Data storage  | Local Parquet              | Dataset small enough   |
| Rendering     | Plotly vs WebGL map        | Simpler implementation |

---

# Future Improvements

If more time were available, I would extend the tool with:

- Multi-match aggregation heatmaps
- Player clustering analysis
- Storm progression visualization
- Kill-feed timeline
- WebGL rendering for large datasets
- Level designer annotations

These improvements would make the tool closer to a **full production telemetry analysis system**.
