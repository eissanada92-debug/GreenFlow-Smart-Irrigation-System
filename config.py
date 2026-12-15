"""
Smart Irrigation System - Configuration Template
=================================================

INSTRUCTIONS:
1. Set OPENWEATHERMAP_API_KEY in your environment.
2. Update CITY and COUNTRY_CODE to your location.

Configuration Sections:
    - API Configuration: OpenWeatherMap API settings
    - System Settings: Operational parameters
    - Decision Thresholds: AI decision override rules
    - Hardware Settings: Raspberry Pi GPIO configuration

Author: Your Name
License: MIT
"""

import os

# =============================================================================
# API CONFIGURATION
# =============================================================================
# OpenWeatherMap API credentials and location settings
# Get your free API key at: https://openweathermap.org/api

API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
CITY = "Tanta"  # Update with your city name
COUNTRY_CODE = "EG"  # Update with your ISO 3166 country code (e.g., US, UK, PK, IN)

# =============================================================================
# SYSTEM SETTINGS
# =============================================================================
# Operational parameters for the irrigation system

LOOP_INTERVAL = 10  # Seconds between each irrigation check cycle
SIMULATION_MODE = True  # True = simulated soil data, False = real GPIO sensor

# =============================================================================
# DECISION THRESHOLDS
# =============================================================================
# Thresholds used by the decision engine to override AI predictions
# All values are percentages (0-100) except temperature (Celsius)

SOIL_MOISTURE_THRESHOLD_MAX = 70.0  # Skip watering if soil moisture > this value
RAIN_FORECAST_THRESHOLD = 60.0  # Skip watering if rain probability > this value
HUMIDITY_HIGH_THRESHOLD = 85.0  # Reduce watering duration if humidity > this value
TEMP_HIGH_THRESHOLD = 35.0  # Increase watering if temperature > this value (heat wave)
SOIL_DRY_THRESHOLD = 30.0  # Soil is considered dry below this value

# =============================================================================
# HARDWARE SETTINGS
# =============================================================================
# Raspberry Pi GPIO configuration for pump control
# Only used when SIMULATION_MODE = False

PUMP_PIN = 18  # BCM GPIO pin number connected to water pump relay
