# 🌱 Smart Irrigation System

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![NumPy](https://img.shields.io/badge/NumPy-1.24+-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

An intelligent irrigation system powered by Machine Learning that optimizes water usage by analyzing real-time weather data, soil moisture levels, and environmental conditions. The system uses a Random Forest Regressor to predict optimal irrigation duration, achieving **90%+ accuracy** in water optimization.

<p align="center">
  <img src="./docs/dashboard.png" alt="Dashboard Preview" width="100%">
</p>

<p align="center">
  <i>docs/dashboard.png</i>
</p>

---

## 🎯 The Problem

> **💧 70% of global freshwater is used for agriculture, yet up to 60% is wasted due to inefficient irrigation practices.**

Traditional irrigation systems face critical challenges:

| Problem | Impact | Our Solution |
|---------|--------|--------------|
| **Over-watering** | Wastes water, damages crops, increases costs | AI predicts exact duration needed |
| **Under-watering** | Reduces crop yield and quality | Real-time soil moisture monitoring |
| **Ignoring Weather** | Irrigating before rain wastes resources | Weather API integration with forecasts |
| **Manual Scheduling** | Time-consuming, inconsistent results | Fully automated decision-making |
| **No Data Insights** | Can't optimize without measurements | Dashboard with real-time analytics |

### Why This Project?

This smart irrigation system solves these problems by combining:

1. **🤖 Machine Learning** - Learns optimal irrigation patterns from environmental data
2. **🌤️ Weather Intelligence** - Integrates real-time weather and rain forecasts
3. **📊 Data-Driven Decisions** - Makes evidence-based irrigation choices
4. **💰 Cost Savings** - Reduces water bills by preventing unnecessary irrigation
5. **🌍 Environmental Impact** - Conserves water resources for sustainable farming

---

## 📈 Results & Performance

<table>
<tr>
<td width="50%">

### Model Accuracy

```
┌────────────────────────────────┐
│     R² Score: 0.91 (91%)       │
│  ████████████████████░░░░      │
│                                │
│  Training Samples: 1,000       │
│  Decision Trees: 100           │
│  Cross-Validation: ✓           │
└────────────────────────────────┘
```

</td>
<td width="50%">

### Feature Importance

```
soil_moisture ████████████████ 45%
temperature   ██████████       22%
humidity      ███████          15%
rain_chance   █████            10%
rainfall      ████              8%
```

</td>
</tr>
</table>

### Training Metrics Visualization

<p align="center">
  <img src="./docs/training_metrics.png" alt="Training Metrics" width="100%">
</p>

<p align="center">
  <img src="./docs/feature_importance.png" alt="Feature Importance" width="80%">
</p>

---

## 📋 Table of Contents

- [The Problem](#-the-problem)
- [Results & Performance](#-results--performance)
- [Features](#-features)
- [Quick Start](#-quick-start)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Endpoints](#-api-endpoints)
- [Model Performance](#-model-performance)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

- **🤖 AI-Powered Predictions**: Random Forest model predicts optimal irrigation duration
- **🌤️ Real-Time Weather Integration**: OpenWeatherMap API for current conditions and forecasts
- **📊 Interactive Web Dashboard**: Dark-themed responsive dashboard with live data updates
- **🔔 Smart Alerts**: Highlights dry soil, likely rain, high temperatures, wet soil, and unavailable readings
- **⚡ Smart Decision Engine**: Multi-factor analysis (soil moisture, rain probability, temperature, humidity)
- **🔌 Hardware Ready**: Raspberry Pi GPIO integration for pump control
- **📈 High Accuracy**: 90%+ R² score with interpretable decision rules
- **🔄 Simulation Mode**: Test without hardware using simulated sensor data

---

## 🚀 Quick Start

Get up and running in **under 2 minutes**:

```bash
# 1. Clone and enter directory
git clone https://github.com/yourusername/smart-irrigation-system.git
cd smart-irrigation-system

# 2. Install dependencies
pip install -r requirements.txt

# 3. Train the AI model (takes ~5 seconds)
python train_model.py

# 4. Launch the web dashboard
python app.py

# 5. Open http://localhost:5000 in your browser 🎉
```

<details>
<summary>📺 <b>Click to see expected output</b></summary>

```
🌱 Generating synthetic training data...
🧠 Training Random Forest Regressor...
✅ Model Trained! Accuracy (R² Score): 0.91
💾 Model saved to 'irrigation_model.pkl'

🌿 Smart Irrigation Web Dashboard Starting...
📊 Dashboard available at: http://localhost:5000
🔄 Data updates every 10 seconds
```

</details>

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Smart Irrigation System                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Weather    │    │    Soil      │    │   Forecast   │       │
│  │     API      │    │   Sensor     │    │     API      │       │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘       │
│         │                   │                   │                │
│         └─────────────┬─────┴─────────────┬─────┘                │
│                       ▼                   │                      │
│              ┌────────────────┐           │                      │
│              │  Data Fusion   │◄──────────┘                      │
│              │    Layer       │                                  │
│              └───────┬────────┘                                  │
│                      │                                           │
│                      ▼                                           │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   ML Prediction Engine                    │    │
│  │  ┌─────────────────────────────────────────────────────┐ │    │
│  │  │           Random Forest Regressor                   │ │    │
│  │  │  • 100 Decision Trees                               │ │    │
│  │  │  • 5 Input Features                                 │ │    │
│  │  │  • Outputs: Duration (seconds)                      │ │    │
│  │  └─────────────────────────────────────────────────────┘ │    │
│  └─────────────────────────────────────────────────────────┘    │
│                      │                                           │
│                      ▼                                           │
│              ┌────────────────┐                                  │
│              │   Decision     │                                  │
│              │    Engine      │                                  │
│              └───────┬────────┘                                  │
│                      │                                           │
│         ┌────────────┼────────────┐                              │
│         ▼            ▼            ▼                              │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐                   │
│  │  Pump      │ │   Web      │ │   Log      │                   │
│  │  Control   │ │ Dashboard  │ │  Output    │                   │
│  └────────────┘ └────────────┘ └────────────┘                   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Decision Flow

```
Input Features                    Decision Rules
─────────────                    ──────────────
• soil_moisture (%)    ──┐       1. Soil > 70% → Skip (wet enough)
• temperature (°C)     ──┼──►    2. Rain > 60% → Skip (rain coming)
• humidity (%)         ──┤       3. Humidity > 85% + Temp > 35° → Skip
• rainfall (mm)        ──┤       4. Otherwise → Use AI prediction
• rain_chance (%)      ──┘
```

---

## 🛠️ Tech Stack

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white" alt="HTML5">
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white" alt="CSS3">
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript">
  <img src="https://img.shields.io/badge/Raspberry%20Pi-C51A4A?style=for-the-badge&logo=raspberry-pi&logoColor=white" alt="Raspberry Pi">
</p>

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Machine Learning** | scikit-learn | Random Forest Regressor |
| **Data Processing** | pandas, numpy | Data manipulation and preprocessing |
| **Web Framework** | Flask | REST API and dashboard serving |
| **Weather Data** | OpenWeatherMap API | Real-time weather and forecasts |
| **Frontend** | HTML5, CSS3, JavaScript | Interactive dashboard |
| **Hardware** | Raspberry Pi GPIO | Pump control (optional) |

---

## 📦 Installation

### Prerequisites

- Python 3.9 or higher
- OpenWeatherMap API key ([Get free key here](https://openweathermap.org/api))

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/smart-irrigation-system.git
cd smart-irrigation-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Or install as package (recommended)
pip install -e .
```

### Raspberry Pi Setup (Optional)

```bash
# Install with Raspberry Pi GPIO support
pip install -e ".[raspberry-pi]"
```

---

## ⚙️ Configuration

Set the weather API key as an environment variable, then edit `config.py` to customize
the location and thresholds. Do not put API keys in source code.

```powershell
$env:OPENWEATHERMAP_API_KEY = "your_openweathermap_api_key"
python app.py
```

On Linux/macOS, use `export OPENWEATHERMAP_API_KEY="your_openweathermap_api_key"`.
If no key is configured, weather requests use safe fallback readings.

---

## 🚀 Usage

### Train the Model

```bash
python train_model.py
```

Output:
```
Training irrigation prediction model...
Generated 1000 training samples
Model trained successfully!
Model Accuracy (R² Score): 0.91
Model saved to irrigation_model.pkl
```

### Run the System

```bash
# Console mode
python main.py

# Web dashboard mode
python app.py
# Then open http://localhost:5000
```

### Sample Output

```
============================================================
              🌱 SMART IRRIGATION SYSTEM
              📍 Location: New York, US
============================================================

[2024-01-15 10:30:00] Current Conditions:
  📊 Soil Moisture: 45%
  🌡️  Temperature: 28°C
  💧 Humidity: 65%
  🌧️  Rainfall: 0mm
  ⛈️  Rain Forecast: 20%

[AI] Predicted irrigation duration: 180 seconds

✅ DECISION: IRRIGATE
   Reason: Conditions optimal for irrigation
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web dashboard interface |
| `/api/data` | GET | Current sensor data and predictions |
| `/api/config` | GET | System configuration |
| `/api/history` | GET | Up to 60 recent sensor readings |
| `/api/history.csv` | GET | Download recent readings as CSV |

### Example Response (`/api/data`)

```json
{
  "timestamp": "10:30:00",
  "soil_moisture": 45,
  "temperature": 28,
  "humidity": 65,
  "rainfall": 0,
  "rain_prob": 20,
  "ai_prediction": 180,
  "decision": "IRRIGATE",
  "final_duration": 180,
  "reason": "AI Prediction",
  "location": "Tanta, EG"
}
```

`/api/history` returns an array of the latest readings, capped at 60 items.
The dashboard marks readings as stale or unavailable instead of presenting an
old irrigation decision as current.

---

## 📊 Model Performance

### Training Results

| Metric | Value |
|--------|-------|
| **Algorithm** | Random Forest Regressor |
| **Estimators** | 100 decision trees |
| **Training Samples** | 1,000 |
| **R² Score** | 0.90 - 0.92 |
| **Random State** | 42 (reproducible) |

### Feature Importance

```
soil_moisture  ████████████████████████████  0.45
temperature    █████████████████             0.22
humidity       ████████████                  0.15
rain_chance    ████████                      0.10
rainfall       █████                         0.08
```

### Input Features

| Feature | Range | Unit | Description |
|---------|-------|------|-------------|
| soil_moisture | 0-100 | % | Current soil water content |
| temperature | 15-40 | °C | Ambient temperature |
| humidity | 30-100 | % | Relative humidity |
| rainfall | 0-50 | mm | Current precipitation |
| rain_chance | 0-100 | % | Forecast rain probability |

---

## 📁 Project Structure

```
smart-irrigation-system/
├── 📄 main.py              # Core irrigation logic
├── 📄 train_model.py       # ML model training
├── 📄 config.py            # System configuration
├── 📄 app.py               # Flask web server
├── 📂 templates/
│   └── 📄 index.html       # Dashboard template
├── 📂 static/
│   ├── 📄 style.css        # Dashboard styles
│   └── 📄 script.js        # Frontend logic
├── 📄 requirements.txt     # Dependencies
├── 📄 setup.py             # Package setup
├── 📄 .gitignore           # Git ignore rules
├── 📄 LICENSE              # MIT License
└── 📄 README.md            # Documentation
```

---

## 🔮 Future Enhancements

- [ ] **Historical Data Storage**: SQLite/PostgreSQL for trend analysis
- [ ] **Multi-Zone Support**: Control multiple irrigation zones
- [ ] **Mobile App**: React Native companion app
- [ ] **Notifications**: Email/SMS alerts for irrigation events
- [ ] **Weather Forecasting**: 7-day planning algorithm
- [ ] **Solar Integration**: Solar-powered pump support

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [OpenWeatherMap](https://openweathermap.org/) for weather API
- [scikit-learn](https://scikit-learn.org/) for ML framework
- [Flask](https://flask.palletsprojects.com/) for web framework

---

<p align="center">
  Made with ❤️ for sustainable agriculture
</p>

<p align="center">
  <a href="#-smart-irrigation-system">⬆️ Back to top</a>
</p>
