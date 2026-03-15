# Player Journey Visualization Tool

An interactive web-based tool that visualizes player movement, combat events, and gameplay patterns in **LILA BLACK** maps.

The system converts raw telemetry data into a visual interface that allows level designers to explore how players actually experience the map.

---

# Features

### Player Journey Visualization

- Displays movement paths for every player
- Distinguishes humans and bots visually

### Event Tracking

- Kill markers
- Death markers
- Loot pickup markers
- Storm deaths

### Heatmap Analytics

- Player traffic density
- Combat hotspots
- Death zones

### Timeline Replay

- Interactive slider to scrub match timeline
- Playback mode to replay matches

### Interactive Filtering

- Filter by map
- Filter by match

---

# Example Visualizations

The tool can show:

- player routes through the map
- areas where combat frequently occurs
- high-traffic navigation paths
- death clusters and storm hazards

These insights help level designers better understand real player behavior.

---

# Project Structure

```
lila-player-visualization
│
├── data/
│   └── player_data/
│
├── minimaps/
│   ├── AmbroseValley_Minimap.png
│   ├── GrandRift_Minimap.png
│   └── Lockdown_Minimap.jpg
│
├── src/
│   ├── data_loader.py
│   ├── coordinate_mapper.py
│   ├── event_processor.py
│
├── app.py
├── requirements.txt
├── ARCHITECTURE.md
├── INSIGHTS.md
└── README.md
```

---

# Installation

Clone the repository:

```
git clone <repo_url>
cd lila-player-visualization
```

Create a virtual environment:

```
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```
pip install -r requirements.txt
```

---

# Running the Application

Start the Streamlit server:

```
streamlit run app.py
```

Open in browser:

```
http://localhost:8501
```

---

# Dataset

The dataset contains **5 days of gameplay telemetry data**.

Each Parquet file represents a **single player's events within a match**.

Key fields include:

- player ID
- match ID
- map ID
- world coordinates
- event type
- timestamp

The system reconstructs matches by grouping files with the same `match_id`.

---

# Deployment

The application can be deployed using:

- Streamlit Cloud
- Render
- Railway

Deployment requires uploading the repository and pointing the service to:

```
streamlit run app.py
```

---

# Future Improvements

Potential enhancements include:

- aggregated cross-match analytics
- advanced clustering of player behavior
- storm progression visualization
- player survival analysis
- map balancing recommendations

---

# License

This project was developed as part of the **LILA APM Written Test** assignment.
