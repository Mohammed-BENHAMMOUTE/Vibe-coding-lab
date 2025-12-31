"""
Smart Farm Monitor Dashboard
A clean, farmer-friendly Streamlit interface for agricultural monitoring.
"""

import streamlit as st
from datetime import datetime
from typing import Dict, Any

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Smart Farm Monitor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Custom CSS for Modern Look
# ---------------------------------------------------------------------------

st.markdown("""
<style>
    /* Main container styling */
    .main > div {
        padding-top: 1rem;
    }
    
    /* Header styling */
    .farm-header {
        background: linear-gradient(135deg, #2d5016 0%, #4a7c23 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
    }
    
    .farm-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
    }
    
    .farm-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1rem;
    }
    
    /* Recommendation card styling */
    .recommendation-card {
        background: linear-gradient(135deg, #f0f9e8 0%, #e8f5e0 100%);
        border-left: 5px solid #4a7c23;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .recommendation-card h3 {
        color: #2d5016;
        margin-top: 0;
    }
    
    .recommendation-card .action {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1a3009;
        margin: 0.5rem 0;
    }
    
    .recommendation-card .reason {
        color: #555;
        font-style: italic;
        margin-top: 0.8rem;
        padding-top: 0.8rem;
        border-top: 1px solid #c5e1a5;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.4rem;
        font-weight: 600;
        color: #2d5016;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e8f5e0;
    }
    
    /* Metric cards enhancement */
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
    }
    
    /* Status badges */
    .status-good {
        background-color: #d4edda;
        color: #155724;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .status-warning {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .status-critical {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Mock Data Functions (Simulating API Responses)
# ---------------------------------------------------------------------------

def get_mock_sensor_data() -> Dict[str, Any]:
    """
    Simulate sensor API response.
    Returns current field conditions.
    """
    # Simulating various scenarios - uncomment different presets to test
    
    # Scenario: Low moisture (needs irrigation)
    return {
        "soil_moisture": 24,
        "soil_moisture_previous": 32,
        "temperature": 34,
        "temperature_previous": 30,
        "humidity": 45,
        "humidity_previous": 52,
        "last_updated": datetime.now(),
    }
    
    # # Scenario: Normal conditions
    # return {
    #     "soil_moisture": 55,
    #     "soil_moisture_previous": 58,
    #     "temperature": 26,
    #     "temperature_previous": 25,
    #     "humidity": 65,
    #     "humidity_previous": 63,
    #     "last_updated": datetime.now(),
    # }
    
    # # Scenario: Overwatering
    # return {
    #     "soil_moisture": 85,
    #     "soil_moisture_previous": 78,
    #     "temperature": 22,
    #     "temperature_previous": 24,
    #     "humidity": 80,
    #     "humidity_previous": 75,
    #     "last_updated": datetime.now(),
    # }


def get_mock_recommendation() -> Dict[str, Any]:
    """
    Simulate recommendation API response.
    Returns actionable advice for the farmer.
    """
    sensor_data = get_mock_sensor_data()
    
    # Decision logic based on sensor data
    if sensor_data["soil_moisture"] < 30:
        if sensor_data["temperature"] > 32:
            return {
                "action": "🚨 Start Irrigation Immediately in All Sectors",
                "urgency": "critical",
                "reason": (
                    f"Soil moisture is critically low at {sensor_data['soil_moisture']}% "
                    f"(threshold: 30%) combined with high temperature of {sensor_data['temperature']}°C. "
                    "Plants are under severe water stress. Irrigate now to prevent crop damage."
                ),
            }
        return {
            "action": "🌿 Start Irrigation in Sector B",
            "urgency": "high",
            "reason": (
                f"Soil moisture dropped to {sensor_data['soil_moisture']}%, "
                "which is below the 30% critical threshold. "
                "Recommended water application: 20mm within the next 12 hours."
            ),
        }
    
    elif sensor_data["soil_moisture"] > 80:
        return {
            "action": "⏸️ Pause All Irrigation Systems",
            "urgency": "warning",
            "reason": (
                f"Soil moisture is high at {sensor_data['soil_moisture']}%. "
                "Risk of overwatering and root rot. Allow soil to drain naturally."
            ),
        }
    
    elif sensor_data["temperature"] > 35:
        return {
            "action": "🌡️ Activate Shade Systems & Light Irrigation",
            "urgency": "high",
            "reason": (
                f"Temperature is extremely high at {sensor_data['temperature']}°C. "
                "Consider light misting to reduce plant heat stress."
            ),
        }
    
    else:
        return {
            "action": "✅ No Action Needed - Conditions Optimal",
            "urgency": "normal",
            "reason": (
                "All sensor readings are within optimal ranges. "
                "Continue monitoring. Next scheduled check in 2 hours."
            ),
        }


def get_mock_alerts() -> list[Dict[str, Any]]:
    """
    Simulate alerts API response.
    Returns list of active alerts for the farm.
    """
    sensor_data = get_mock_sensor_data()
    alerts = []
    
    # Temperature-based alerts
    if sensor_data["temperature"] > 32:
        alerts.append({
            "type": "warning",
            "icon": "☀️",
            "title": "HEAT ADVISORY",
            "message": (
                f"Temperature at {sensor_data['temperature']}°C. "
                "High evaporation risk today. Monitor soil moisture closely."
            ),
        })
    
    if sensor_data["temperature"] > 38:
        alerts.append({
            "type": "error",
            "icon": "🔥",
            "title": "EXTREME HEAT WARNING",
            "message": (
                "Temperature exceeding safe limits! "
                "Take immediate action to protect crops."
            ),
        })
    
    # Moisture-based alerts
    if sensor_data["soil_moisture"] < 25:
        alerts.append({
            "type": "error",
            "icon": "💧",
            "title": "CRITICAL LOW MOISTURE",
            "message": (
                f"Soil moisture at {sensor_data['soil_moisture']}% - "
                "immediate irrigation required to prevent crop stress."
            ),
        })
    
    # Humidity-based alerts
    if sensor_data["humidity"] > 85:
        alerts.append({
            "type": "warning",
            "icon": "🍄",
            "title": "FUNGAL DISEASE RISK",
            "message": (
                f"High humidity at {sensor_data['humidity']}%. "
                "Monitor for signs of mold or fungal infections."
            ),
        })
    
    # Add a sample forecast alert
    alerts.append({
        "type": "info",
        "icon": "🌧️",
        "title": "WEATHER FORECAST",
        "message": "Light rain expected tomorrow (60% chance). Consider delaying fertilizer application.",
    })
    
    return alerts


def get_status_color(value: float, low_threshold: float, high_threshold: float) -> str:
    """Determine status color based on thresholds."""
    if value < low_threshold:
        return "inverse"  # Red (critical low)
    elif value > high_threshold:
        return "off"  # Red (critical high)
    else:
        return "normal"  # Green (good)


# ---------------------------------------------------------------------------
# Dashboard Layout
# ---------------------------------------------------------------------------

def render_header():
    """Render the main header section."""
    sensor_data = get_mock_sensor_data()
    last_update = sensor_data["last_updated"].strftime("%B %d, %Y at %I:%M %p")
    
    st.markdown(f"""
    <div class="farm-header">
        <h1>🌾 Smart Farm Monitor</h1>
        <p>📍 North Field • Last updated: {last_update}</p>
    </div>
    """, unsafe_allow_html=True)


def render_metrics_section():
    """Render the key metrics section with colored indicators."""
    st.markdown('<div class="section-header">📊 Current Conditions</div>', unsafe_allow_html=True)
    
    sensor_data = get_mock_sensor_data()
    
    col1, col2, col3 = st.columns(3)
    
    # Soil Moisture
    with col1:
        moisture = sensor_data["soil_moisture"]
        moisture_delta = moisture - sensor_data["soil_moisture_previous"]
        
        # Determine status
        if moisture < 30:
            status = "🔴 Low"
            help_text = "Below 30% - irrigation needed"
        elif moisture > 80:
            status = "🟡 High"
            help_text = "Above 80% - overwatering risk"
        else:
            status = "🟢 Optimal"
            help_text = "30-80% - healthy range"
        
        st.metric(
            label=f"💧 Soil Moisture ({status})",
            value=f"{moisture}%",
            delta=f"{moisture_delta:+.0f}% from last reading",
            delta_color="normal" if moisture >= 30 else "inverse",
            help=help_text,
        )
    
    # Temperature
    with col2:
        temp = sensor_data["temperature"]
        temp_delta = temp - sensor_data["temperature_previous"]
        
        if temp > 35:
            status = "🔴 High"
            help_text = "Above 35°C - heat stress risk"
        elif temp < 10:
            status = "🔵 Low"
            help_text = "Below 10°C - cold stress risk"
        else:
            status = "🟢 Optimal"
            help_text = "10-35°C - healthy range"
        
        st.metric(
            label=f"🌡️ Temperature ({status})",
            value=f"{temp}°C",
            delta=f"{temp_delta:+.1f}°C from last reading",
            delta_color="inverse" if temp > 35 else "normal",
            help=help_text,
        )
    
    # Humidity
    with col3:
        humidity = sensor_data["humidity"]
        humidity_delta = humidity - sensor_data["humidity_previous"]
        
        if humidity > 85:
            status = "🟡 High"
            help_text = "Above 85% - disease risk"
        elif humidity < 30:
            status = "🟡 Low"
            help_text = "Below 30% - may need misting"
        else:
            status = "🟢 Optimal"
            help_text = "30-85% - healthy range"
        
        st.metric(
            label=f"💨 Humidity ({status})",
            value=f"{humidity}%",
            delta=f"{humidity_delta:+.0f}% from last reading",
            delta_color="normal",
            help=help_text,
        )


def render_recommendation_section():
    """Render the main recommendation/action section."""
    st.markdown('<div class="section-header">🧠 What Should I Do Now?</div>', unsafe_allow_html=True)
    
    recommendation = get_mock_recommendation()
    
    # Style based on urgency
    if recommendation["urgency"] == "critical":
        bg_color = "#ffebee"
        border_color = "#c62828"
        text_color = "#b71c1c"
    elif recommendation["urgency"] == "high":
        bg_color = "#fff3e0"
        border_color = "#ef6c00"
        text_color = "#e65100"
    elif recommendation["urgency"] == "warning":
        bg_color = "#fffde7"
        border_color = "#f9a825"
        text_color = "#f57f17"
    else:
        bg_color = "#e8f5e9"
        border_color = "#2e7d32"
        text_color = "#1b5e20"
    
    st.markdown(f"""
    <div style="
        background: {bg_color};
        border-left: 5px solid {border_color};
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    ">
        <div style="font-size: 1.4rem; font-weight: 600; color: {text_color}; margin-bottom: 0.8rem;">
            {recommendation["action"]}
        </div>
        <div style="
            color: #555;
            font-size: 1rem;
            padding-top: 0.8rem;
            border-top: 1px solid {border_color}40;
        ">
            <strong>Why:</strong> {recommendation["reason"]}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✅ Mark as Done", use_container_width=True):
            st.success("Action logged! Great work.")
    with col2:
        if st.button("⏰ Remind Later", use_container_width=True):
            st.info("Reminder set for 2 hours from now.")
    with col3:
        if st.button("📝 Add Notes", use_container_width=True):
            st.text_input("Quick note:", placeholder="e.g., Sector B pump needs maintenance")


def render_alerts_section():
    """Render the active alerts section."""
    st.markdown('<div class="section-header">⚠️ Active Alerts</div>', unsafe_allow_html=True)
    
    alerts = get_mock_alerts()
    
    if not alerts:
        st.success("✅ No active alerts - all systems normal!")
        return
    
    for alert in alerts:
        icon = alert["icon"]
        title = alert["title"]
        message = alert["message"]
        
        if alert["type"] == "error":
            st.error(f"**{icon} {title}**\n\n{message}")
        elif alert["type"] == "warning":
            st.warning(f"**{icon} {title}**\n\n{message}")
        else:
            st.info(f"**{icon} {title}**\n\n{message}")


def render_quick_stats():
    """Render a quick stats sidebar section."""
    st.markdown('<div class="section-header">📈 Today\'s Summary</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **💧 Water Usage**  
        Today: 450L  
        Weekly avg: 520L  
        *↓ 13% below average*
        """)
        
    with col2:
        st.markdown("""
        **🌱 Crop Health**  
        Status: Good  
        Growth stage: Flowering  
        *Days to harvest: ~21*
        """)


def render_footer():
    """Render the footer with refresh and help options."""
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("📞 Call Support", use_container_width=True):
            st.info("Support: +1-800-FARM-HELP")
    
    with col3:
        st.caption("Smart Farm Monitor v1.0 • Data updates every 15 minutes")


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------

def main():
    """Main dashboard entry point."""
    # Render all sections
    render_header()
    render_metrics_section()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Two-column layout for recommendation and alerts
    left_col, right_col = st.columns([3, 2])
    
    with left_col:
        render_recommendation_section()
    
    with right_col:
        render_alerts_section()
    
    st.markdown("<br>", unsafe_allow_html=True)
    render_quick_stats()
    render_footer()


if __name__ == "__main__":
    main()
