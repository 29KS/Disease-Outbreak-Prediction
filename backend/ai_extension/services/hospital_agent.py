import httpx


async def find_nearby_hospitals(weather_context: dict, location: str | None, limit: int = 6) -> dict:
    """Optional OpenStreetMap facility discovery; results are not endorsements."""
    lat, lon = weather_context.get("latitude"), weather_context.get("longitude")
    if lat is None or lon is None:
        return {"available": False, "facilities": [],
                "message": "Coordinates unavailable; nearby healthcare facilities could not be searched."}
    query = f"""[out:json][timeout:15];(
      node["amenity"~"hospital|clinic"](around:10000,{lat},{lon});
      way["amenity"~"hospital|clinic"](around:10000,{lat},{lon});
      relation["amenity"~"hospital|clinic"](around:10000,{lat},{lon});
    );out center tags;"""
    try:
        async with httpx.AsyncClient(timeout=22.0) as client:
            response = await client.post("https://overpass-api.de/api/interpreter",
                                         content=query,
                                         headers={"Content-Type": "text/plain"})
            response.raise_for_status()
            facilities = []
            for item in response.json().get("elements", []):
                tags = item.get("tags", {})
                center = item.get("center", item)
                facilities.append({
                    "name": tags.get("name", "Unnamed healthcare facility"),
                    "type": tags.get("amenity"),
                    "address": ", ".join(x for x in [
                        tags.get("addr:street"), tags.get("addr:city"),
                        tags.get("addr:postcode")] if x),
                    "latitude": center.get("lat"),
                    "longitude": center.get("lon"),
                    "map_url": (f"https://www.openstreetmap.org/?mlat={center.get('lat')}&mlon={center.get('lon')}#map=17/{center.get('lat')}/{center.get('lon')}"
                                if center.get("lat") is not None else None)
                })
                if len(facilities) >= limit: break
            return {"available": True, "facilities": facilities,
                    "source": "OpenStreetMap / Overpass",
                    "message": "Map data may be incomplete or outdated. Verify facility services and availability before travelling."}
    except Exception as exc:
        return {"available": False, "facilities": [],
                "message": f"Nearby facility lookup unavailable ({type(exc).__name__})."}
