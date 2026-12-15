from unittest.mock import Mock, patch

import app as dashboard
import main


def test_history_endpoint_returns_at_most_sixty_recent_readings():
    with dashboard.data_lock:
        dashboard.history.clear()
        for index in range(65):
            dashboard.history.append({"timestamp": str(index)})

    response = dashboard.app.test_client().get("/api/history")

    assert response.status_code == 200
    readings = response.get_json()
    assert len(readings) == 60
    assert readings[0]["timestamp"] == "5"
    assert readings[-1]["timestamp"] == "64"

    with dashboard.data_lock:
        dashboard.history.clear()


def test_forecast_uses_forecast_endpoint_and_converts_probability_to_percent():
    response = Mock(status_code=200)
    response.json.return_value = {"list": [{"pop": 0.42}]}

    with patch.object(main.config, "API_KEY", "test-key"), patch.object(
        main.requests, "get", return_value=response
    ) as get:
        probability = main.get_forecast_rain_prob()

    assert probability == 42
    assert "/data/2.5/forecast?" in get.call_args.args[0]
    assert get.call_args.kwargs["timeout"] == 10


def test_history_csv_download_includes_header_and_recent_reading():
    with dashboard.data_lock:
        dashboard.history.clear()
        dashboard.history.append({
            "timestamp": "12:30:00",
            "soil_moisture": 32.5,
            "decision": "IRRIGATE",
            "reason": "Dry soil",
        })

    response = dashboard.app.test_client().get("/api/history.csv")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert "attachment;" in response.headers["Content-Disposition"]
    assert b"timestamp,soil_moisture" in response.data
    assert b"12:30:00,32.5" in response.data

    with dashboard.data_lock:
        dashboard.history.clear()


def test_dashboard_marks_initial_data_as_unavailable():
    response = dashboard.app.test_client().get("/api/data")

    assert response.status_code == 200
    assert response.get_json()["state"] in {"LOADING", "MODEL_MISSING"}
