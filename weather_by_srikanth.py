import json
import tkinter as tk
from tkinter import messagebox
from urllib.parse import urlencode
from urllib.request import urlopen


WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Heavy rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def get_json(url):
    with urlopen(url, timeout=15) as response:
        return json.load(response)


def find_location(city, state):
    query = urlencode({
        "name": city,
        "count": 100,
        "language": "en",
        "format": "json",
    })
    data = get_json(f"https://geocoding-api.open-meteo.com/v1/search?{query}")

    for place in data.get("results", []):
        same_city = str(place.get("name", "")).casefold() == city.casefold()
        same_state = str(place.get("admin1", "")).casefold() == state.casefold()
        is_us = place.get("country_code") == "US"

        if same_city and same_state and is_us:
            return place

    return None


def show_weather():
    city = city_entry.get().strip()
    state = state_entry.get().strip()

    if not city or not state:
        messagebox.showerror("Missing information", "Enter both a city and a state.")
        return

    result_label.config(text="Loading weather...")

    try:
        place = find_location(city, state)
        if place is None:
            result_label.config(text="")
            messagebox.showerror(
                "Location not found",
                "Couldn't find that city in the specified US state. "
                "Try the full state name.",
            )
            return

        query = urlencode({
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation,weather_code,wind_speed_10m"
            ),
            "timezone": "auto",
        })
        data = get_json(f"https://api.open-meteo.com/v1/forecast?{query}")
        current = data["current"]
        code = current["weather_code"]
        description = WEATHER_DESCRIPTIONS.get(code, "Other conditions")

        result_label.config(
            text=(
                f"{place['name']}, {place.get('admin1', state)}\n"
                f"Conditions: {description}\n"
                f"Temperature: {current['temperature_2m']} °C\n"
                f"Feels like: {current['apparent_temperature']} °C\n"
                f"Humidity: {current['relative_humidity_2m']}%\n"
                f"Wind: {current['wind_speed_10m']} km/h\n"
                f"Precipitation: {current['precipitation']} mm"
            )
        )
    except (OSError, ValueError, KeyError) as error:
        result_label.config(text="")
        messagebox.showerror("Weather unavailable", str(error))


app = tk.Tk()
app.title("WeatherBySrikanth")
app.resizable(False, False)

tk.Label(app, text="City:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
city_entry = tk.Entry(app, width=28)
city_entry.grid(row=0, column=1, padx=10, pady=8)

tk.Label(app, text="State:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
state_entry = tk.Entry(app, width=28)
state_entry.grid(row=1, column=1, padx=10, pady=8)

tk.Button(app, text="Get Weather", command=show_weather).grid(
    row=2, column=0, columnspan=2, pady=10
)

result_label = tk.Label(app, text="", justify="left", wraplength=320)
result_label.grid(row=3, column=0, columnspan=2, padx=12, pady=10)

app.mainloop()
