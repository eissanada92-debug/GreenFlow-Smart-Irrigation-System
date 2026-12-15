"""
Smart Irrigation System - Main Module
======================================

This module contains the core logic for the AI-powered irrigation system.
It handles data acquisition from sensors and weather APIs, applies machine
learning predictions, and makes intelligent irrigation decisions.

Modules:
    - Data Acquisition: Soil moisture and weather data collection
    - AI Prediction: ML model inference for irrigation duration
    - Decision Engine: Rule-based logic with AI prediction integration

Example:
    Run the system from command line:
    
        $ python main.py
    
    Or import and use programmatically:
    
        >>> from main import run_system
        >>> run_system()

Author: Your Name
License: MIT
"""

import time
import random
import logging
import requests
import joblib
import pandas as pd
import config
from datetime import datetime

logger = logging.getLogger(__name__)


def get_soil_moisture():
    """Get current soil moisture reading from sensor or simulation.
    
    In simulation mode, returns a random value between 20-80%.
    In production mode, reads from GPIO-connected soil moisture sensor.
    
    Returns:
        float: Soil moisture percentage (0-100).
        
    Note:
        Set config.SIMULATION_MODE = False for real hardware readings.
        GPIO sensor integration requires RPi.GPIO library.
    """
    if config.SIMULATION_MODE:
        return round(random.uniform(20, 80), 2)
    else:
        # TODO: Add GPIO sensor reading code here
        return 0


def get_weather_data():
    """Fetch current weather data from OpenWeatherMap API.
    
    Retrieves temperature, humidity, and rainfall data for the configured
    city and country from the OpenWeatherMap API.
    
    Returns:
        tuple: A tuple containing:
            - temperature (float): Current temperature in Celsius.
            - humidity (float): Relative humidity percentage.
            - rainfall (float): Rainfall in last hour in millimeters.
            
    Raises:
        No exceptions raised; returns fallback values (25.0, 50.0, 0.0) on error.
        
    Example:
        >>> temp, humidity, rainfall = get_weather_data()
        >>> print(f"Temperature: {temp}°C")
        Temperature: 28°C
    """
    if not config.API_KEY:
        logger.warning("OPENWEATHERMAP_API_KEY is not configured; using fallback weather readings.")
        return 25.0, 50.0, 0.0

    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={config.CITY},{config.COUNTRY_CODE}&appid={config.API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code != 200:
            print(f"⚠️ API Error: {data.get('message', 'Unknown error')}")
            return 25.0, 50.0, 0.0  # Fallback values

        temp = data['main']['temp']
        humidity = data['main']['humidity']
        rainfall = data['rain'].get('1h', 0) if 'rain' in data else 0
            
        return temp, humidity, rainfall

    except Exception as e:
        print(f"⚠️ Connection Error: {e}")
        return 25.0, 50.0, 0.0  # Fallback values


def get_forecast_rain_prob():
    """Fetch rain probability from weather forecast API.
    
    Queries the OpenWeatherMap forecast API to get the probability
    of precipitation (PoP) for the next forecast period.
    
    Returns:
        float: Rain probability as percentage (0-100).
               Returns 0.0 on API error or connection failure.
               
    Note:
        The API returns PoP as 0.0-1.0, which is converted to percentage.
    """
    if not config.API_KEY:
        return 0.0

    try:
        url = f"https://api.openweathermap.org/data/2.5/forecast?q={config.CITY},{config.COUNTRY_CODE}&appid={config.API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            return data['list'][0]['pop'] * 100  # Convert 0.0-1.0 to percentage
        return 0.0
    except requests.RequestException as e:
        print(f"⚠️ Forecast API Error: {e}")
        return 0.0
    except (KeyError, IndexError, TypeError, ValueError) as e:
        print(f"⚠️ Invalid forecast response: {e}")
        return 0.0


def predict_irrigation(model, soil, temp, hum, rain, pop):
    """Predict optimal irrigation duration using trained ML model.
    
    Uses a Random Forest Regressor model to predict the recommended
    irrigation duration based on current environmental conditions.
    
    Args:
        model: Trained scikit-learn model (RandomForestRegressor).
        soil (float): Soil moisture percentage (0-100).
        temp (float): Temperature in Celsius.
        hum (float): Humidity percentage (0-100).
        rain (float): Current rainfall in millimeters.
        pop (float): Probability of precipitation percentage (0-100).
        
    Returns:
        float: Predicted irrigation duration in seconds (minimum 0).
        
    Example:
        >>> model = joblib.load('irrigation_model.pkl')
        >>> duration = predict_irrigation(model, 45, 28, 65, 0, 20)
        >>> print(f"Recommended: {duration} seconds")
        Recommended: 180.5 seconds
    """
    input_data = pd.DataFrame([[soil, temp, hum, rain, pop]], 
                              columns=['soil_moisture', 'temperature', 'humidity', 'rainfall', 'rain_chance'])
    predicted_seconds = model.predict(input_data)[0]
    return max(0, round(predicted_seconds, 2))


def make_decision(predicted_time, soil, temp, hum, rain_prob):
    """Apply rule-based decision logic to override or adjust AI predictions.
    
    Implements a decision engine that combines AI predictions with
    expert rules to determine the final irrigation decision. Rules
    can skip, reduce, or increase irrigation based on conditions.
    
    Decision Rules (in priority order):
        1. SKIP if soil moisture > threshold (soil already wet)
        2. SKIP if rain probability > threshold (rain coming)
        3. REDUCE 50% if humidity > threshold (less evaporation)
        4. INCREASE 20% if hot + dry soil (heat wave conditions)
    
    Args:
        predicted_time (float): AI-predicted irrigation duration in seconds.
        soil (float): Soil moisture percentage (0-100).
        temp (float): Temperature in Celsius.
        hum (float): Humidity percentage (0-100).
        rain_prob (float): Rain probability percentage (0-100).
        
    Returns:
        tuple: A tuple containing:
            - decision (str): "IRRIGATE" or "SKIP".
            - final_time (int): Adjusted irrigation duration in seconds.
            - reason (str): Human-readable explanation of the decision.
            
    Example:
        >>> decision, duration, reason = make_decision(180, 75, 28, 65, 20)
        >>> print(f"{decision}: {reason}")
        SKIP: Soil moisture high (75%)
    """
    decision = "IRRIGATE"
    final_time = predicted_time
    reason = "AI Prediction"

    # Rule 1: Skip if soil already wet
    if soil > config.SOIL_MOISTURE_THRESHOLD_MAX:
        decision = "SKIP"
        final_time = 0
        reason = f"Soil moisture high ({soil}%)"
    # Rule 2: Skip if rain is coming
    elif rain_prob > config.RAIN_FORECAST_THRESHOLD:
        decision = "SKIP"
        final_time = 0
        reason = f"Rain forecast high ({rain_prob}%)"
    # Rule 3: Reduce time if high humidity (less evaporation)
    elif hum > config.HUMIDITY_HIGH_THRESHOLD:
        final_time = final_time * 0.5
        reason = "High Humidity (Reduced by 50%)"
    # Rule 4: Increase time if heat wave + dry soil
    elif temp > config.TEMP_HIGH_THRESHOLD and soil < config.SOIL_DRY_THRESHOLD:
        final_time = final_time * 1.2
        reason = "Heat Wave (Increased by 20%)"

    if final_time <= 0:
        decision = "SKIP"
        final_time = 0
    
    return decision, int(final_time), reason


def run_system():
    """Main entry point to run the smart irrigation system.
    
    Initializes the system, loads the ML model, and enters the main
    control loop. The loop continuously:
        1. Gathers sensor and weather data
        2. Gets AI prediction for irrigation duration
        3. Applies decision rules
        4. Displays results to console
        5. Waits for configured interval before next check
    
    The system can be stopped gracefully with Ctrl+C.
    
    Raises:
        SystemExit: If the ML model file is not found.
        
    Note:
        Run train_model.py first to generate the model file.
        
    Example:
        >>> python main.py
        Or:
        >>> from main import run_system
        >>> run_system()
    """
    print("--------------------------------------------------")
    print("   🌿 SMART IRRIGATION SYSTEM - AI POWERED 🌿")
    print("--------------------------------------------------")
    print("Loading Machine Learning Model...")
    
    try:
        model = joblib.load('irrigation_model.pkl')
        print("✅ Model Loaded Successfully.")
    except:
        print("❌ Model not found! Please run 'train_model.py' first.")
        return

    print(f"System Running... Checking every {config.LOOP_INTERVAL} seconds.")
    print("--------------------------------------------------\n")
    print("👉 Press Ctrl+C to stop the system safely.\n")

    try:
        while True:
            # Step 1: Gather sensor and weather data
            soil_moisture = get_soil_moisture()
            temp, humidity, rainfall = get_weather_data()
            rain_prob = get_forecast_rain_prob()

            # Step 2: Get AI prediction
            ai_duration = predict_irrigation(model, soil_moisture, temp, humidity, rainfall, rain_prob)

            # Step 3: Apply rule-based decision logic
            status, final_duration, reason = make_decision(ai_duration, soil_moisture, temp, humidity, rain_prob)

            # Step 4: Display results
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"[{timestamp}] 📡 SENSOR DATA REPORT")
            print(f"   🔹 Soil Moisture:  {soil_moisture}%")
            print(f"   🔹 Temperature:    {temp}°C")
            print(f"   🔹 Humidity:       {humidity}%")
            print(f"   🔹 Rain Forecast:  {rain_prob}%")
            print(f"   🤖 AI Raw Pred:    {ai_duration} seconds")
            print(f"   ⚡ DECISION:       {status}")
            
            if status == "IRRIGATE":
                print(f"   💧 PUMP STATUS:    ON for {final_duration} seconds")
                print(f"   📝 REASON:         {reason}")
            else:
                print(f"   🚫 PUMP STATUS:    OFF")
                print(f"   📝 REASON:         {reason}")
                
            print("-" * 50)
            time.sleep(config.LOOP_INTERVAL)

    except KeyboardInterrupt:
        print("\n\n🛑 SYSTEM STOPPED BY USER")
        print("   Shutting down safely...")
        print("--------------------------------------------------")

if __name__ == "__main__":
    run_system()