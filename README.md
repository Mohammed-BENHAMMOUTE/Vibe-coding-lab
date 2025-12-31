# Smart Agriculture Backend

A simple Smart Agriculture Backend using FastAPI and SQLite (via SQLAlchemy).

## Features

- **Data Ingestion**: POST endpoint `/ingest` accepts sensor data (soil_moisture, temperature, humidity)
- **Mock Sensor Data**: Utility function for testing with static sensor readings
- **Recommendation Engine**: GET endpoint `/recommend/{crop_type}` returns irrigation recommendations
- **Persistence**: All sensor data and recommendations stored in SQLite

## Project Structure

```
smart-agriculture/
├── main.py          # FastAPI routes
├── logic.py         # Recommendation engine
├── models.py        # SQLAlchemy models
├── database.py      # Database configuration
├── pyproject.toml   # Project dependencies
└── README.md
```

## Installation

```bash
# Install dependencies using uv
uv sync

# Or create virtual environment and install
uv venv
source .venv/bin/activate
uv pip install -e .
```

## Running the Server

```bash
uv run uvicorn main:app --reload
```

## API Endpoints

### POST /ingest
Ingest sensor data:
```bash
curl -X POST "http://localhost:8000/ingest" \
     -H "Content-Type: application/json" \
     -d '{"soil_moisture": 25.5, "temperature": 28.0, "humidity": 65.0}'
```

### GET /recommend/{crop_type}
Get recommendation for a crop:
```bash
curl "http://localhost:8000/recommend/wheat"
```

### GET /mock-reading
Get a mock sensor reading for testing:
```bash
curl "http://localhost:8000/mock-reading"
```
