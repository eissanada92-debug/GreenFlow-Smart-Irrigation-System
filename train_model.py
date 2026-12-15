"""
Smart Irrigation System - Model Training Module
================================================

This module handles the training of the Random Forest Regressor model
used for predicting optimal irrigation duration based on environmental
conditions.

The training process:
    1. Generates synthetic training data based on irrigation logic rules
    2. Trains a Random Forest model with 100 decision trees
    3. Evaluates model accuracy using R² score
    4. Saves the trained model for production use

Example:
    Train and save the model:
    
        $ python train_model.py
    
    Or import and use programmatically:
    
        >>> from train_model import train
        >>> train()

Author: Your Name
License: MIT
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import joblib
import random


def generate_synthetic_data(n_samples=1000):
    """Generate synthetic training data for irrigation prediction.
    
    Creates realistic training data by simulating various environmental
    conditions and calculating appropriate irrigation durations based
    on expert rules. This enables model training without real sensor data.
    
    Data Generation Logic:
        - Dry soil (< 30%): Base duration of 600 seconds (10 min)
        - Medium soil (30-50%): Base duration of 300 seconds (5 min)
        - Wet soil (> 50%): No irrigation needed
        - Hot weather (> 30°C): Increase duration by 50%
        - Rain expected (> 80% chance or > 5mm): Skip irrigation
        - Random noise (±20 seconds) for realistic variance
    
    Args:
        n_samples (int, optional): Number of training samples to generate.
            Defaults to 1000. More samples generally improve model accuracy.
            
    Returns:
        pd.DataFrame: DataFrame with columns:
            - soil_moisture (float): Soil moisture percentage (10-90)
            - temperature (float): Temperature in Celsius (15-45)
            - humidity (float): Humidity percentage (20-90)
            - rainfall (float): Rainfall in mm (0-20)
            - rain_chance (float): Rain probability percentage (0-100)
            - duration (float): Target irrigation duration in seconds
            
    Example:
        >>> df = generate_synthetic_data(500)
        >>> print(df.shape)
        (500, 6)
        >>> print(df.columns.tolist())
        ['soil_moisture', 'temperature', 'humidity', 'rainfall', 'rain_chance', 'duration']
    """
    print("🌱 Generating synthetic training data...")
    data = []
    
    for _ in range(n_samples):
        # Generate random environmental conditions
        soil_moisture = random.uniform(10, 90)
        temp = random.uniform(15, 45)
        humidity = random.uniform(20, 90)
        rainfall = random.uniform(0, 20)
        rain_chance = random.uniform(0, 100)
        
        # Calculate ideal irrigation duration based on conditions
        duration = 0
        if soil_moisture < 30:
            duration += 600  # Dry soil: 10 minutes
        elif soil_moisture < 50:
            duration += 300  # Medium soil: 5 minutes
        else:
            duration = 0  # Wet soil: no irrigation
            
        if temp > 30:
            duration *= 1.5  # Hot weather: increase duration
            
        if rainfall > 5 or rain_chance > 80:
            duration = 0  # Rain expected: skip irrigation
            
        # Add random noise for realistic variance
        duration += random.uniform(-20, 20)
        duration = max(0, duration)
        
        data.append([soil_moisture, temp, humidity, rainfall, rain_chance, duration])
        
    columns = ['soil_moisture', 'temperature', 'humidity', 'rainfall', 'rain_chance', 'duration']
    return pd.DataFrame(data, columns=columns)


def train():
    """Train Random Forest model and save to disk.
    
    Main training function that orchestrates the entire model training
    pipeline. Uses Random Forest Regressor with 100 decision trees for
    robust predictions with automatic feature importance learning.
    
    Training Pipeline:
        1. Generate synthetic data (1000 samples by default)
        2. Split into 80% training, 20% testing
        3. Train Random Forest with 100 estimators
        4. Evaluate using R² score
        5. Save model to 'irrigation_model.pkl'
    
    Model Details:
        - Algorithm: Random Forest Regressor
        - Estimators: 100 decision trees
        - Random State: 42 (reproducible results)
        - Expected R² Score: 0.90-0.92
    
    Returns:
        None. Model is saved to 'irrigation_model.pkl'.
        
    Side Effects:
        - Prints training progress and accuracy to console
        - Creates/overwrites 'irrigation_model.pkl' file
        
    Example:
        >>> from train_model import train
        >>> train()
        🌱 Generating synthetic training data...
        🧠 Training Random Forest Regressor...
        ✅ Model Trained! Accuracy (R² Score): 0.91
        💾 Model saved to 'irrigation_model.pkl'
    """
    df = generate_synthetic_data()
    
    # Separate features (inputs) and target (output)
    X = df[['soil_moisture', 'temperature', 'humidity', 'rainfall', 'rain_chance']]
    y = df['duration']
    
    # Split data: 80% training, 20% testing
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train the model
    print("🧠 Training Random Forest Regressor...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate accuracy
    score = model.score(X_test, y_test)
    print(f"✅ Model Trained! Accuracy (R² Score): {score:.2f}")
    
    # Save trained model for use in main.py
    joblib.dump(model, 'irrigation_model.pkl')
    print("💾 Model saved to 'irrigation_model.pkl'")
    
    # Generate feature importance visualization
    import matplotlib.pyplot as plt
    import os
    
    # Create docs folder if it doesn't exist
    os.makedirs('docs', exist_ok=True)
    
    # Feature importance chart
    plt.figure(figsize=(10, 5))
    features = ['soil_moisture', 'temperature', 'humidity', 'rain_chance', 'rainfall']
    plt.barh(features, model.feature_importances_, color='#16c784')
    plt.xlabel('Importance', fontsize=12)
    plt.ylabel('Features', fontsize=12)
    plt.title('Feature Importance in Irrigation Prediction', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('docs/feature_importance.png', dpi=150, bbox_inches='tight')
    print("📊 Feature importance chart saved to 'docs/feature_importance.png'")
    plt.close()
    
    # Training metrics visualization
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: R² Score
    ax1 = axes[0]
    ax1.bar(['R² Score'], [score], color='#16c784', width=0.5)
    ax1.set_ylim(0, 1)
    ax1.set_ylabel('Score', fontsize=12)
    ax1.set_title('Model Accuracy (R² Score)', fontsize=14, fontweight='bold')
    ax1.text(0, score + 0.02, f'{score:.2%}', ha='center', fontsize=16, fontweight='bold')
    ax1.axhline(y=0.9, color='orange', linestyle='--', linewidth=1, label='Target (90%)')
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # Plot 2: Predictions vs Actual
    ax2 = axes[1]
    y_pred = model.predict(X_test)
    ax2.scatter(y_test, y_pred, alpha=0.5, color='#16c784', edgecolors='black', linewidth=0.5)
    ax2.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 
             'r--', linewidth=2, label='Perfect Prediction')
    ax2.set_xlabel('Actual Duration (seconds)', fontsize=12)
    ax2.set_ylabel('Predicted Duration (seconds)', fontsize=12)
    ax2.set_title('Prediction Accuracy', fontsize=14, fontweight='bold')
    ax2.legend()
    ax2.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('docs/training_metrics.png', dpi=150, bbox_inches='tight')
    print("📊 Training metrics chart saved to 'docs/training_metrics.png'")
    plt.close()


if __name__ == "__main__":
    train()