from mcp.server.fastmcp import FastMCP
from typing import Optional, Dict, Any, List
import requests, html, time, json, os

mcp = FastMCP("FunTools")

# Configuration
MAX_RETRIES = 3
BACKOFF_FACTOR = 2
INITIAL_BACKOFF = 0.5
PREFS_FILE = "user_preferences.json"


# ---- Retry & Rate-Limit Backoff Helper ----
def http_get_with_retry(url: str, params: Optional[Dict] = None, timeout: int = 20) -> Optional[Dict[str, Any]]:
    """Perform GET request with exponential backoff retry logic."""
    for attempt in range(MAX_RETRIES):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code == 429:  # Too Many Requests
                if attempt < MAX_RETRIES - 1:
                    wait_time = INITIAL_BACKOFF * (BACKOFF_FACTOR ** attempt)
                    print(f"Rate limited. Backing off for {wait_time}s...")
                    time.sleep(wait_time)
                    continue
            r.raise_for_status()
            return r.json()
        except requests.exceptions.Timeout:
            if attempt < MAX_RETRIES - 1:
                wait_time = INITIAL_BACKOFF * (BACKOFF_FACTOR ** attempt)
                print(f"Timeout. Retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
            raise
        except requests.exceptions.RequestException as e:
            if attempt == MAX_RETRIES - 1:
                raise
            wait_time = INITIAL_BACKOFF * (BACKOFF_FACTOR ** attempt)
            print(f"Request failed: {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
    return None


# ---- User Preferences Helper ----
def load_preferences() -> Dict[str, Any]:
    """Load user preferences from JSON file."""
    if os.path.exists(PREFS_FILE):
        try:
            with open(PREFS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"favorite_genres": ["fiction", "mystery"]}


def save_preferences(prefs: Dict[str, Any]):
    """Save user preferences to JSON file."""
    try:
        with open(PREFS_FILE, "w") as f:
            json.dump(prefs, f, indent=2)
    except Exception as e:
        print(f"Error saving preferences: {e}")


# ---- City to Coordinates (Open-Meteo Geocoding) ----
@mcp.tool()
def city_to_coords(city: str) -> Dict[str, Any]:
    """Convert city name to coordinates via Open-Meteo geocoding API.
    
    Returns latitude, longitude, name, and country for the first match.
    """
    try:
        url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        }
        data = http_get_with_retry(url, params=params)
        if not data or not data.get("results"):
            return {"error": f"City '{city}' not found"}
        
        result = data["results"][0]
        return {
            "city": result.get("name"),
            "country": result.get("country"),
            "latitude": result.get("latitude"),
            "longitude": result.get("longitude"),
            "admin1": result.get("admin1"),
        }
    except Exception as e:
        return {"error": f"city_to_coords error: {e}"}


# ---- Weather (Open-Meteo) ----
@mcp.tool()
def get_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """Current weather at coordinates via Open-Meteo.

    Returns a small dict with temperature, windspeed and weathercode where available.
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": True,
            "timezone": "auto",
        }
        data = http_get_with_retry(url, params=params)
        return data.get("current_weather", {}) if data else {"error": "Failed to fetch weather"}
    except Exception as e:
        return {"error": f"weather error: {e}"}


# ---- Book recs (Open Library) with User Preferences ----
@mcp.tool()
def book_recs(topic: Optional[str] = None, limit: int = 5) -> Dict[str, Any]:
    """Simple book suggestions for a topic via Open Library search.
    
    If topic is not provided, uses user's favorite genres from preferences.
    """
    try:
        # Use user preferences if topic not provided
        if not topic:
            prefs = load_preferences()
            genres = prefs.get("favorite_genres", ["fiction"])
            topic = genres[0] if genres else "fiction"
        
        url = "https://openlibrary.org/search.json"
        params = {"q": topic, "limit": limit}
        data = http_get_with_retry(url, params=params)
        
        if not data:
            return {"error": "Failed to fetch books"}
        
        docs = data.get("docs", [])
        picks: List[Dict[str, Any]] = []
        for d in docs:
            picks.append({
                "title": d.get("title"),
                "author": (d.get("author_name") or ["Unknown"])[0],
                "year": d.get("first_publish_year"),
                "work": d.get("key"),
            })
        return {"topic": topic, "results": picks}
    except Exception as e:
        return {"error": f"book_recs error: {e}"}


# ---- Jokes (JokeAPI) ----
@mcp.tool()
def random_joke() -> Dict[str, Any]:
    """Return a safe, single-line joke."""
    try:
        url = "https://v2.jokeapi.dev/joke/Any?type=single&safe-mode"
        data = http_get_with_retry(url, params=None)
        return {"joke": data.get("joke", "No joke found")} if data else {"error": "Failed to fetch joke"}
    except Exception as e:
        return {"error": f"joke error: {e}"}


# ---- Dog pic (Dog CEO) ----
@mcp.tool()
def random_dog() -> Dict[str, Any]:
    """Return a random dog image URL."""
    try:
        url = "https://dog.ceo/api/breeds/image/random"
        data = http_get_with_retry(url, params=None)
        return data if data else {"error": "Failed to fetch dog image"}
    except Exception as e:
        return {"error": f"dog error: {e}"}


# ---- Trivia (Open Trivia DB) ----
@mcp.tool()
def trivia() -> Dict[str, Any]:
    """Return one multiple-choice trivia question."""
    try:
        url = "https://opentdb.com/api.php?amount=1&type=multiple"
        data = http_get_with_retry(url, params=None)
        
        if not data:
            return {"error": "Failed to fetch trivia"}
        
        results = data.get("results", [])
        if not results:
            return {"error": "no trivia"}
        
        q = results[0]
        q["question"] = html.unescape(q["question"])
        q["correct_answer"] = html.unescape(q["correct_answer"])
        q["incorrect_answers"] = [html.unescape(x) for x in q["incorrect_answers"]]
        return q
    except Exception as e:
        return {"error": f"trivia error: {e}"}


# ---- Update User Preferences ----
@mcp.tool()
def set_favorite_genres(genres: str) -> Dict[str, Any]:
    """Update user's favorite genres (comma-separated).
    
    Example: set_favorite_genres("mystery,science fiction,romance")
    """
    try:
        prefs = load_preferences()
        genre_list = [g.strip() for g in genres.split(",")]
        prefs["favorite_genres"] = genre_list
        save_preferences(prefs)
        return {"status": "success", "favorite_genres": genre_list}
    except Exception as e:
        return {"error": f"Failed to set preferences: {e}"}


# ---- Get User Preferences ----
@mcp.tool()
def get_preferences() -> Dict[str, Any]:
    """Get user's current preferences."""
    try:
        prefs = load_preferences()
        return prefs
    except Exception as e:
        return {"error": f"Failed to get preferences: {e}"}


if __name__ == "__main__":
    mcp.run()  # stdio server
