import urllib.request
import urllib.parse
import json
from typing import Any

_WMO_CODE_MAP: dict[int, str] = {
    0:  "快晴",
    1:  "ほぼ晴れ",
    2:  "一部曇り",
    3:  "曇り",
    45: "霧",
    48: "霧（着氷性）",
    51: "霧雨（弱）",
    53: "霧雨",
    55: "霧雨（強）",
    61: "小雨",
    63: "雨",
    65: "大雨",
    71: "小雪",
    73: "雪",
    75: "大雪",
    77: "霧雪",
    80: "にわか雨（弱）",
    81: "にわか雨",
    82: "にわか雨（強）",
    85: "にわか雪（弱）",
    86: "にわか雪（強）",
    95: "雷雨",
    96: "雷雨（雹あり）",
    99: "雷雨（大粒の雹あり）",
}


def _wmo_label(code: int) -> str:
    return _WMO_CODE_MAP.get(code, f"不明（コード {code}）")


def _fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "weather-agent/1.0"})
    with urllib.request.urlopen(req, timeout=10) as res:
        return json.loads(res.read().decode())


def _geocode(city: str) -> tuple[float, float, str]:
    params = urllib.parse.urlencode({"name": city, "count": 1, "language": "ja", "format": "json"})
    data = _fetch_json(f"https://geocoding-api.open-meteo.com/v1/search?{params}")
    results = data.get("results")
    if not results:
        raise ValueError(f"「{city}」の地名が見つかりませんでした。別の都市名をお試しください。")
    r = results[0]
    display_name = r.get("name", city)
    if r.get("admin1"):
        display_name += f"（{r['admin1']}）"
    return r["latitude"], r["longitude"], display_name


def get_current_weather(city: str) -> dict[str, Any]:
    """指定した都市の現在の天気を取得する。

    Args:
        city: 都市名（例: 東京、大阪、Osaka、London）

    Returns:
        現在の天気情報を含む辞書。エラー時は error キーにメッセージを格納。
    """
    try:
        lat, lon, display_name = _geocode(city)
        params = urllib.parse.urlencode({
            "latitude":    lat,
            "longitude":   lon,
            "current":     "temperature_2m,apparent_temperature,weathercode,windspeed_10m,relativehumidity_2m,precipitation",
            "timezone":    "auto",
            "wind_speed_unit": "ms",
        })
        data = _fetch_json(f"https://api.open-meteo.com/v1/forecast?{params}")
        c = data["current"]
        return {
            "city":               display_name,
            "temperature":        f"{c['temperature_2m']}°C",
            "feels_like":         f"{c['apparent_temperature']}°C",
            "condition":          _wmo_label(c["weathercode"]),
            "humidity":           f"{c['relativehumidity_2m']}%",
            "wind_speed":         f"{c['windspeed_10m']} m/s",
            "precipitation":      f"{c['precipitation']} mm",
            "data_source":        "Open-Meteo (open-meteo.com)",
        }
    except ValueError as e:
        return {"error": str(e)}
    except Exception as e:
        return {"error": f"天気データの取得に失敗しました: {e}"}


def get_weather_forecast(city: str, days: int = 3) -> dict[str, Any]:
    """指定した都市の天気予報を取得する。

    Args:
        city: 都市名（例: 東京、大阪、Osaka、London）
        days: 予報日数（1〜7日、デフォルト3日）

    Returns:
        日別天気予報を含む辞書。エラー時は error キーにメッセージを格納。
    """
    days = max(1, min(days, 7))
    try:
        lat, lon, display_name = _geocode(city)
        params = urllib.parse.urlencode({
            "latitude":     lat,
            "longitude":    lon,
            "daily":        "weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
            "timezone":     "auto",
            "forecast_days": days,
        })
        data = _fetch_json(f"https://api.open-meteo.com/v1/forecast?{params}")
        d = data["daily"]
        forecast = []
        for i in range(len(d["time"])):
            forecast.append({
                "date":                   d["time"][i],
                "condition":              _wmo_label(d["weathercode"][i]),
                "temp_max":               f"{d['temperature_2m_max'][i]}°C",
                "temp_min":               f"{d['temperature_2m_min'][i]}°C",
                "precipitation_sum":      f"{d['precipitation_sum'][i]} mm",
                "precipitation_prob_max": f"{d['precipitation_probability_max'][i]}%",
            })
        return {
            "city":        display_name,
            "forecast":    forecast,
            "data_source": "Open-Meteo (open-meteo.com)",
        }
    except ValueError as e:
        return {"error": str(e)}
    except Exception as e:
        return {"error": f"予報データの取得に失敗しました: {e}"}
