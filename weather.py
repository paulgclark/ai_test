import sys
import requests

CITIES = [
    {"rank":  1, "city": "New York",          "state": "NY", "lat":  40.7128, "lon":  -74.0060},
    {"rank":  2, "city": "Los Angeles",        "state": "CA", "lat":  34.0522, "lon": -118.2437},
    {"rank":  3, "city": "Chicago",            "state": "IL", "lat":  41.8781, "lon":  -87.6298},
    {"rank":  4, "city": "Houston",            "state": "TX", "lat":  29.7604, "lon":  -95.3698},
    {"rank":  5, "city": "Phoenix",            "state": "AZ", "lat":  33.4484, "lon": -112.0740},
    {"rank":  6, "city": "Philadelphia",       "state": "PA", "lat":  39.9526, "lon":  -75.1652},
    {"rank":  7, "city": "San Antonio",        "state": "TX", "lat":  29.4241, "lon":  -98.4936},
    {"rank":  8, "city": "San Diego",          "state": "CA", "lat":  32.7157, "lon": -117.1611},
    {"rank":  9, "city": "Dallas",             "state": "TX", "lat":  32.7767, "lon":  -96.7970},
    {"rank": 10, "city": "San Jose",           "state": "CA", "lat":  37.3382, "lon": -121.8863},
    {"rank": 11, "city": "Austin",             "state": "TX", "lat":  30.2672, "lon":  -97.7431},
    {"rank": 12, "city": "Jacksonville",       "state": "FL", "lat":  30.3322, "lon":  -81.6557},
    {"rank": 13, "city": "Fort Worth",         "state": "TX", "lat":  32.7555, "lon":  -97.3308},
    {"rank": 14, "city": "Columbus",           "state": "OH", "lat":  39.9612, "lon":  -82.9988},
    {"rank": 15, "city": "Charlotte",          "state": "NC", "lat":  35.2271, "lon":  -80.8431},
    {"rank": 16, "city": "Indianapolis",       "state": "IN", "lat":  39.7684, "lon":  -86.1581},
    {"rank": 17, "city": "San Francisco",      "state": "CA", "lat":  37.7749, "lon": -122.4194},
    {"rank": 18, "city": "Seattle",            "state": "WA", "lat":  47.6062, "lon": -122.3321},
    {"rank": 19, "city": "Denver",             "state": "CO", "lat":  39.7392, "lon": -104.9903},
    {"rank": 20, "city": "Nashville",          "state": "TN", "lat":  36.1627, "lon":  -86.7816},
    {"rank": 21, "city": "Oklahoma City",      "state": "OK", "lat":  35.4676, "lon":  -97.5164},
    {"rank": 22, "city": "El Paso",            "state": "TX", "lat":  31.7619, "lon": -106.4850},
    {"rank": 23, "city": "Washington",         "state": "DC", "lat":  38.9072, "lon":  -77.0369},
    {"rank": 24, "city": "Las Vegas",          "state": "NV", "lat":  36.1699, "lon": -115.1398},
    {"rank": 25, "city": "Louisville",         "state": "KY", "lat":  38.2527, "lon":  -85.7585},
    {"rank": 26, "city": "Memphis",            "state": "TN", "lat":  35.1495, "lon":  -90.0490},
    {"rank": 27, "city": "Portland",           "state": "OR", "lat":  45.5051, "lon": -122.6750},
    {"rank": 28, "city": "Baltimore",          "state": "MD", "lat":  39.2904, "lon":  -76.6122},
    {"rank": 29, "city": "Milwaukee",          "state": "WI", "lat":  43.0389, "lon":  -87.9065},
    {"rank": 30, "city": "Albuquerque",        "state": "NM", "lat":  35.0844, "lon": -106.6504},
    {"rank": 31, "city": "Tucson",             "state": "AZ", "lat":  32.2226, "lon": -110.9747},
    {"rank": 32, "city": "Fresno",             "state": "CA", "lat":  36.7378, "lon": -119.7871},
    {"rank": 33, "city": "Sacramento",         "state": "CA", "lat":  38.5816, "lon": -121.4944},
    {"rank": 34, "city": "Mesa",               "state": "AZ", "lat":  33.4152, "lon": -111.8315},
    {"rank": 35, "city": "Kansas City",        "state": "MO", "lat":  39.0997, "lon":  -94.5786},
    {"rank": 36, "city": "Atlanta",            "state": "GA", "lat":  33.7490, "lon":  -84.3880},
    {"rank": 37, "city": "Omaha",              "state": "NE", "lat":  41.2565, "lon":  -95.9345},
    {"rank": 38, "city": "Colorado Springs",   "state": "CO", "lat":  38.8339, "lon": -104.8214},
    {"rank": 39, "city": "Raleigh",            "state": "NC", "lat":  35.7796, "lon":  -78.6382},
    {"rank": 40, "city": "Long Beach",         "state": "CA", "lat":  33.7701, "lon": -118.1937},
    {"rank": 41, "city": "Virginia Beach",     "state": "VA", "lat":  36.8529, "lon":  -75.9780},
    {"rank": 42, "city": "Minneapolis",        "state": "MN", "lat":  44.9778, "lon":  -93.2650},
    {"rank": 43, "city": "Tampa",              "state": "FL", "lat":  27.9506, "lon":  -82.4572},
    {"rank": 44, "city": "New Orleans",        "state": "LA", "lat":  29.9511, "lon":  -90.0715},
    {"rank": 45, "city": "Arlington",          "state": "TX", "lat":  32.7357, "lon":  -97.1081},
    {"rank": 46, "city": "Wichita",            "state": "KS", "lat":  37.6872, "lon":  -97.3301},
    {"rank": 47, "city": "Bakersfield",        "state": "CA", "lat":  35.3733, "lon": -119.0187},
    {"rank": 48, "city": "Aurora",             "state": "CO", "lat":  39.7294, "lon": -104.8319},
    {"rank": 49, "city": "Anaheim",            "state": "CA", "lat":  33.8366, "lon": -117.9143},
    {"rank": 50, "city": "Santa Ana",          "state": "CA", "lat":  33.7455, "lon": -117.8677},
]


def fetch_high_temps(cities):
    lats = ",".join(str(c["lat"]) for c in cities)
    lons = ",".join(str(c["lon"]) for c in cities)
    params = {
        "latitude": lats,
        "longitude": lons,
        "daily": "temperature_2m_max",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",
        "forecast_days": 1,
    }
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params=params,
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def parse_results(cities, api_data):
    rows = []
    for city, result in zip(cities, api_data):
        temp = result["daily"]["temperature_2m_max"][0]
        date = result["daily"]["time"][0]
        rows.append({**city, "high_f": temp, "date": date})
    return rows


def display_table(rows):
    date = rows[0]["date"] if rows else "unknown"
    header = f"{'#':<4}  {'City':<20}  {'ST':<2}  {'High (F)':>8}"
    sep = "-" * len(header)
    print(f"\nForecast High Temperatures — Top 50 US Cities")
    print(f"Date: {date}   Source: Open-Meteo (open-meteo.com)\n")
    print(header)
    print(sep)
    for r in rows:
        temp_str = f"{r['high_f']:.1f}" if r["high_f"] is not None else "N/A"
        print(f"{r['rank']:<4}  {r['city']:<20}  {r['state']:<2}  {temp_str:>8}")
    print(sep)


def main():
    print("Fetching weather data for top 50 US cities...")
    try:
        api_data = fetch_high_temps(CITIES)
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to Open-Meteo API. Check your internet connection.")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print("Error: Request timed out after 15 seconds.")
        sys.exit(1)
    except requests.exceptions.HTTPError as e:
        print(f"Error: API returned HTTP {e.response.status_code}: {e.response.text[:200]}")
        sys.exit(1)

    rows = parse_results(CITIES, api_data)
    display_table(rows)


if __name__ == "__main__":
    main()
