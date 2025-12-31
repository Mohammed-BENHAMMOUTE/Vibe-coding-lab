"""
SQLAlchemy models for Smart Agriculture Backend.
Defines SensorData and Recommendation tables.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class SensorData(Base):
    """
    Model for storing sensor readings.
    Each record represents a snapshot of environmental conditions.
    """
    __tablename__ = "sensor_data"
    
    id = Column(Integer, primary_key=True, index=True)
    soil_moisture = Column(Float, nullable=False)  # Percentage (0-100)
    temperature = Column(Float, nullable=False)     # Celsius
    humidity = Column(Float, nullable=False)        # Percentage (0-100)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to recommendations generated from this data
    recommendations = relationship("Recommendation", back_populates="sensor_data")
    
    def __repr__(self):
        return f"<SensorData(id={self.id}, moisture={self.soil_moisture}%, temp={self.temperature}°C)>"


class Recommendation(Base):
    """
    Model for storing generated recommendations.
    Links to the sensor data that triggered the recommendation.
    """
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    crop_type = Column(String, nullable=False)
    recommendation_text = Column(String, nullable=False)
    confidence = Column(Float, default=1.0)  # Confidence level (0-1)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Foreign key to sensor data
    sensor_data_id = Column(Integer, ForeignKey("sensor_data.id"), nullable=True)
    sensor_data = relationship("SensorData", back_populates="recommendations")
    
    def __repr__(self):
        return f"<Recommendation(id={self.id}, crop={self.crop_type}, action={self.recommendation_text})>"
