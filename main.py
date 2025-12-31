"""
Smart Agriculture Backend - FastAPI Application
Main entry point with API routes for sensor data ingestion and recommendations.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db, init_db
from models import SensorData, Recommendation
from logic import (
    SensorReading,
    get_recommendation,
    get_mock_sensor_reading,
)


# Pydantic models for request/response validation
class SensorDataInput(BaseModel):
    """Input schema for sensor data ingestion."""
    soil_moisture: float = Field(..., ge=0, le=100, description="Soil moisture percentage (0-100)")
    temperature: float = Field(..., ge=-50, le=60, description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Air humidity percentage (0-100)")


class SensorDataResponse(BaseModel):
    """Response schema for ingested sensor data."""
    id: int
    soil_moisture: float
    temperature: float
    humidity: float
    message: str

    class Config:
        from_attributes = True


class MockReadingResponse(BaseModel):
    """Response schema for mock sensor readings."""
    soil_moisture: float
    temperature: float
    humidity: float
    note: str


class RecommendationResponse(BaseModel):
    """Response schema for recommendations."""
    id: int
    crop_type: str
    action: str
    reason: str
    confidence: float
    sensor_data: dict


# Application lifespan handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    yield


# Create FastAPI application
app = FastAPI(
    title="Smart Agriculture API",
    description="A simple backend for smart agriculture with sensor data ingestion and crop recommendations",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Smart Agriculture API",
        "version": "0.1.0",
        "endpoints": {
            "POST /ingest": "Ingest sensor data",
            "GET /recommend/{crop_type}": "Get recommendation for a crop",
            "GET /mock-reading": "Get mock sensor reading for testing",
        }
    }


@app.post("/ingest", response_model=SensorDataResponse)
async def ingest_sensor_data(
    data: SensorDataInput,
    db: Session = Depends(get_db)
):
    """
    Ingest sensor data from IoT devices.
    
    Accepts soil moisture, temperature, and humidity readings,
    stores them in the database, and returns the created record.
    """
    # Create database record
    sensor_record = SensorData(
        soil_moisture=data.soil_moisture,
        temperature=data.temperature,
        humidity=data.humidity,
    )
    
    db.add(sensor_record)
    db.commit()
    db.refresh(sensor_record)
    
    return SensorDataResponse(
        id=sensor_record.id,
        soil_moisture=sensor_record.soil_moisture,
        temperature=sensor_record.temperature,
        humidity=sensor_record.humidity,
        message="Sensor data ingested successfully"
    )


@app.get("/mock-reading", response_model=MockReadingResponse)
async def get_mock_reading():
    """
    Get a mock sensor reading for testing purposes.
    
    Returns static sensor values that can be used to test
    the /ingest endpoint without real sensors.
    """
    mock = get_mock_sensor_reading()
    return MockReadingResponse(
        soil_moisture=mock.soil_moisture,
        temperature=mock.temperature,
        humidity=mock.humidity,
        note="This is a static mock reading for testing. Use these values with POST /ingest"
    )


@app.get("/recommend/{crop_type}", response_model=RecommendationResponse)
async def get_crop_recommendation(
    crop_type: str,
    db: Session = Depends(get_db)
):
    """
    Get farming recommendation for a specific crop type.
    
    Fetches the latest sensor data from the database and uses
    the recommendation engine to suggest actions (e.g., irrigate).
    
    Supported crops: wheat, rice, corn, tomato (or any other - uses defaults)
    """
    # Get the latest sensor data
    latest_sensor = db.query(SensorData).order_by(SensorData.id.desc()).first()
    
    if not latest_sensor:
        raise HTTPException(
            status_code=404,
            detail="No sensor data available. Please ingest sensor data first using POST /ingest"
        )
    
    # Create sensor reading from database record
    sensor_reading = SensorReading(
        soil_moisture=latest_sensor.soil_moisture,
        temperature=latest_sensor.temperature,
        humidity=latest_sensor.humidity,
    )
    
    # Get recommendation from logic engine
    result = get_recommendation(sensor_reading, crop_type)
    
    # Store recommendation in database
    recommendation_record = Recommendation(
        crop_type=crop_type,
        recommendation_text=result.action,
        confidence=result.confidence,
        sensor_data_id=latest_sensor.id,
    )
    
    db.add(recommendation_record)
    db.commit()
    db.refresh(recommendation_record)
    
    return RecommendationResponse(
        id=recommendation_record.id,
        crop_type=crop_type,
        action=result.action,
        reason=result.reason,
        confidence=result.confidence,
        sensor_data={
            "id": latest_sensor.id,
            "soil_moisture": latest_sensor.soil_moisture,
            "temperature": latest_sensor.temperature,
            "humidity": latest_sensor.humidity,
        }
    )

@app.get("/history/sensor")
async def get_sensor_history(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get recent sensor data history."""
    records = db.query(SensorData).order_by(SensorData.id.desc()).limit(limit).all()
    return {
        "count": len(records),
        "data": [
            {
                "id": r.id,
                "soil_moisture": r.soil_moisture,
                "temperature": r.temperature,
                "humidity": r.humidity,
                "timestamp": r.timestamp,
            }
            for r in records
        ]
    }


@app.get("/history/recommendations")
async def get_recommendation_history(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get recent recommendation history."""
    records = db.query(Recommendation).order_by(Recommendation.id.desc()).limit(limit).all()
    return {
        "count": len(records),
        "data": [
            {
                "id": r.id,
                "crop_type": r.crop_type,
                "recommendation": r.recommendation_text,
                "confidence": r.confidence,
                "sensor_data_id": r.sensor_data_id,
                "timestamp": r.timestamp,
            }
            for r in records
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
