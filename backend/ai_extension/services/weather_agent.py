from datetime import date, timedelta
import httpx


async def get_weather_history(location: str | None, days: int = 56) -> dict:
    if not location:
        return {"available": False, "message": "No location supplied; weather history was not queried.", "daily": []}
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            geo = await client.get("https://geocoding-api.open-meteo.com/v1/search",
                                   params={"name": location, "count": 1, "language": "en", "format": "json"})
            geo.raise_for_status()
            results = geo.json().get("results") or []
            if not results:
                return {"available": False, "message": "Location could not be geocoded.", "daily": []}
            place = results[0]
            end = date.today() - timedelta(days=1)
            start = end - timedelta(days=days - 1)
            response = await client.get("https://archive-api.open-meteo.com/v1/archive", params={
                "latitude": place["latitude"], "longitude": place["longitude"],
                "start_date": start.isoformat(), "end_date": end.isoformat(),
                "daily": "temperature_2m_mean,precipitation_sum",
                "hourly": "relative_humidity_2m", "timezone": "auto"
            })
            response.raise_for_status()
            data = response.json()
            daily = data.get("daily") or {}
            rows = []
            dates = daily.get("time") or []
            humidity_by_date = {}
            hourly = data.get("hourly") or {}
            for timestamp, humidity in zip(hourly.get("time") or [], hourly.get("relative_humidity_2m") or []):
                day = timestamp[:10]
                if humidity is not None:
                    humidity_by_date.setdefault(day, []).append(humidity)
            for i, day in enumerate(dates):
                humidity_values = humidity_by_date.get(day, [])
                rows.append({
                    "date": day,
                    "temperature_mean_c": (daily.get("temperature_2m_mean") or [None] * len(dates))[i],
                    "precipitation_sum_mm": (daily.get("precipitation_sum") or [None] * len(dates))[i],
                    "relative_humidity_mean_percent": round(sum(humidity_values) / len(humidity_values), 1) if humidity_values else None
                })
            temps = [r["temperature_mean_c"] for r in rows if r["temperature_mean_c"] is not None]
            rains = [r["precipitation_sum_mm"] for r in rows if r["precipitation_sum_mm"] is not None]
            humidities = [r["relative_humidity_mean_percent"] for r in rows if r["relative_humidity_mean_percent"] is not None]
            summary = {
                "mean_temperature_c": round(sum(temps) / len(temps), 1) if temps else None,
                "total_precipitation_mm": round(sum(rains), 1) if rains else None,
                "mean_relative_humidity_percent": round(sum(humidities) / len(humidities), 1) if humidities else None
            }
            return {"available": True, "location": place.get("name"),
                    "country": place.get("country"), "latitude": place["latitude"],
                    "longitude": place["longitude"], "start_date": start.isoformat(),
                    "end_date": end.isoformat(), "days_requested": days,
                    "daily": rows, "summary": summary,
                    "source": "Open-Meteo Historical Weather API",
                    "message": "Historical environmental context only; not an individual diagnostic indicator."}
    except Exception as exc:
        return {"available": False, "message": f"Weather history unavailable ({type(exc).__name__}).", "daily": []}
