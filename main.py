from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx
import reverse_geocoder as rg # Import the offline geocoder library

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- INITIALIZATION ---
# We do a dummy search at startup to load the city database into memory.
# This makes subsequent searches instant.
print("Loading Offline Geocoding Database...")
rg.search((0, 0)) 
print("Database Loaded! Ready for unlimited calls.")

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/weather/{lat}/{lon}")
async def get_weather_by_coords(request: Request, lat: float, lon: float):
    async with httpx.AsyncClient() as client:
        
        # --- STEP 1: REVERSE GEOCODING (UNLIMITED & OFFLINE) ---
        # We use the local library instead of asking a remote server.
        # This is fast, free, and will never get you blocked.
        display_name = f"Coordinates: {lat}, {lon}"
        
        try:
            # rg.search takes a tuple of (lat, lon)
            # It returns a list of dictionaries (we usually want the first one)
            results = rg.search((lat, lon))
            
            if results:
                place = results[0]
                city = place.get('name', '')
                country = place.get('cc', '') # 'cc' is Country Code (e.g., PK, US)
                admin = place.get('admin1', '') # Region/State (e.g., Punjab)
                
                # Format: "Near Lahore, Punjab, PK"
                display_name = f"Near {city}, {admin}, {country}"
                print(f"DEBUG: Found location -> {display_name}")
                
        except Exception as e:
            print(f"ERROR in Offline Geocoding: {str(e)}")

        # --- STEP 2: Fetch Weather Data (Open-Meteo) ---
        om_url = "https://api.open-meteo.com/v1/forecast"
        om_params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,precipitation,cloud_cover,uv_index,wind_speed_10m,wind_direction_10m,weather_code",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,cloud_cover,uv_index,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,uv_index_max,weather_code",
            "timezone": "auto",
            "forecast_days": 7
        }
        
        om_response = await client.get(om_url, params=om_params)
        om_data = om_response.json()
        
        if om_data.get("error"):
            raise HTTPException(status_code=400, detail="Invalid Coordinates")

        # --- STEP 3: Organize Data ---
        current = om_data.get("current", {})
        hourly = om_data.get("hourly", {})
        daily = om_data.get("daily", {})

        weather_data = {
            "city": display_name, 
            "current_weather": {
                "temperature": current.get("temperature_2m"),
                "windspeed": current.get("wind_speed_10m"),
                "winddirection": current.get("wind_direction_10m"),
                "precipitation": current.get("precipitation"),
                "cloudcover": current.get("cloud_cover"),
                "uv_index": current.get("uv_index"),
                "weathercode": current.get("weather_code"),
                "humidity": current.get("relative_humidity_2m")
            },
            "forecast": {
                "hourly": {
                    "time": hourly.get("time"),
                    "temperature_2m": hourly.get("temperature_2m"),
                    "uv_index": hourly.get("uv_index"),
                },
                "daily": {
                    "time": daily.get("time"),
                    "temperature_max": daily.get("temperature_2m_max"),
                    "temperature_min": daily.get("temperature_2m_min"),
                    "uv_index_max": daily.get("uv_index_max"),
                },
            },
        }

        return templates.TemplateResponse("weather.html", {
            "request": request, 
            "data": weather_data
        })