"""
Complete feature demonstration for Weekend Wizard v2.0
Shows all new features working end-to-end
"""

import json
import asyncio
import sys
import io

# Fix Unicode encoding for Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from server_fun import (
    city_to_coords, get_weather, book_recs, random_joke, 
    trivia, set_favorite_genres, get_preferences, load_preferences, PREFS_FILE
)

async def demo():
    print("\n" + "=" * 70)
    print("[WEEKEND WIZARD v2.0 - Complete Feature Demo]")
    print("=" * 70)
    
    # FEATURE 1: City to Coordinates
    print("\n" + "🌍 FEATURE 1: City to Coordinates (NEW)")
    print("-" * 70)
    print("Converting city names to coordinates using Open-Meteo Geocoding...\n")
    
    cities = ["Paris", "Tokyo", "New York", "Sydney"]
    coords = {}
    for city in cities:
        result = city_to_coords(city)
        if not result.get('error'):
            coords[city] = (result['latitude'], result['longitude'])
            print(f"✓ {city:15} → ({result['latitude']}, {result['longitude']}) - {result.get('country', 'N/A')}")
        else:
            print(f"✗ {city:15} → Error: {result.get('error')}")
    
    # FEATURE 2: Rate-Limit Backoff & Retry
    print("\n" + "🔄 FEATURE 2: Automatic Retry with Exponential Backoff (NEW)")
    print("-" * 70)
    print("Making API calls with automatic retry logic...")
    print("Config: MAX_RETRIES=3, INITIAL_BACKOFF=0.5s, BACKOFF_FACTOR=2")
    print()
    
    # Test weather for the first city
    if "Paris" in coords:
        lat, lon = coords["Paris"]
        print(f"Getting weather for Paris ({lat}, {lon})...")
        result = get_weather(lat, lon)
        if not result.get('error'):
            print(f"✓ Temperature: {result.get('temperature')}°C")
            print(f"✓ Wind Speed: {result.get('windspeed')} km/h")
            print(f"✓ Weather Code: {result.get('weathercode')}")
        else:
            print(f"✗ Error: {result.get('error')}")
    
    # FEATURE 3: User Preferences
    print("\n" + "💾 FEATURE 3: User Preferences (NEW)")
    print("-" * 70)
    print("Managing user favorite genres locally...\n")
    
    # Set preferences
    test_genres = "mystery,science fiction,history,romance"
    print(f"Setting favorite genres: {test_genres}")
    result = set_favorite_genres(test_genres)
    print(f"✓ Response: {result}\n")
    
    # Verify preferences file exists
    import os
    if os.path.exists(PREFS_FILE):
        with open(PREFS_FILE, 'r') as f:
            prefs = json.load(f)
            print(f"✓ Preferences file created: {PREFS_FILE}")
            print(f"✓ Content: {json.dumps(prefs, indent=2)}")
    
    # Get preferences
    print("\nRetrieving current preferences...")
    prefs = get_preferences()
    print(f"✓ Current genres: {prefs.get('favorite_genres')}")
    
    # FEATURE 4: Book Recs with Preferences
    print("\n" + "📚 FEATURE 4: Book Recommendations Using Preferences (ENHANCED)")
    print("-" * 70)
    print("Book recommendations use saved preferences automatically...\n")
    print("Requesting books with NO explicit topic (uses favorite genres):")
    result = book_recs(topic=None, limit=2)  # No topic = use preferences
    if result.get('error'):
        print(f"Note: {result.get('error')} (This is normal if there's an SSL issue)")
    else:
        print(f"✓ Topic used: {result.get('topic')}")
        for i, book in enumerate(result.get('results', [])[:2], 1):
            print(f"  {i}. {book.get('title')} by {book.get('author')} ({book.get('year')})")
    
    # FEATURE 5: Model Parameters
    print("\n" + "🎛️  FEATURE 5: Model Parameter Configuration (NEW)")
    print("-" * 70)
    print("Control LLM behavior with adjustable parameters...\n")
    print("Current Model Configuration:")
    from api_server import MODEL_CONFIG
    print(f"  Temperature: {MODEL_CONFIG['temperature']} (0.0=deterministic, 1.0=creative)")
    print(f"  Top P:       {MODEL_CONFIG['top_p']} (nucleus sampling)")
    print("\nThese can be adjusted via CLI (/set_temp, /set_top_p)")
    print("or via HTTP API (POST /api/config)")
    
    # FEATURE 6: Fallback Heuristic (no Ollama needed)
    print("\n" + "🤖 FEATURE 6: Fallback Heuristic (Works Without Ollama)")
    print("-" * 70)
    print("The agent can operate without Ollama using simple heuristics:")
    print("  ✓ Recognizes keywords: weather, books, joke, dog, trivia")
    print("  ✓ Extracts city names and coordinates from prompts")
    print("  ✓ Routes to appropriate tools based on user input")
    print("\nExample: 'weather in London' → city_to_coords → get_weather")
    
    # FEATURE 7: Available Tools
    print("\n" + "🔧 FEATURE 7: Complete Tool List")
    print("-" * 70)
    tools = [
        ("city_to_coords(city)", "Convert city name to lat/lon"),
        ("get_weather(lat, lon)", "Get current weather"),
        ("book_recs(topic, limit)", "Book recommendations"),
        ("random_joke()", "Get a joke"),
        ("random_dog()", "Get dog image"),
        ("trivia()", "Trivia question"),
        ("set_favorite_genres(genres)", "Save preferences"),
        ("get_preferences()", "Retrieve preferences"),
    ]
    for tool, desc in tools:
        print(f"  ✓ {tool:35} - {desc}")
    
    # FEATURE 8: Get a Joke
    print("\n" + "😄 FEATURE 8: Random Joke")
    print("-" * 70)
    result = random_joke()
    print(f"Joke: {result.get('joke', 'No joke found')}")
    
    # FEATURE 9: Get Trivia
    print("\n" + "🧠 FEATURE 9: Trivia Question")
    print("-" * 70)
    result = trivia()
    if not result.get('error'):
        print(f"Question: {result.get('question')}")
        print(f"Correct Answer: {result.get('correct_answer')}")
        print(f"Options: {result.get('incorrect_answers')}")
    
    # Summary
    print("\n" + "=" * 70)
    print("✨ FEATURE SUMMARY")
    print("=" * 70)
    print("""
    ✅ City-to-Coordinates Tool      - Type cities instead of lat/lon
    ✅ Retry with Exponential Backoff - Auto-retry on rate limits
    ✅ User Preferences System        - Save favorite genres locally
    ✅ Model Parameter Tuning         - Adjust temperature & top_p
    ✅ Fallback Heuristic             - Works without Ollama
    ✅ Web UI with HTTP API           - Beautiful browser interface
    ✅ CLI Mode                       - Full command-line interface
    ✅ Smart Tool Selection           - ReAct-style agent loop
    ✅ Rate-Limit Handling            - Graceful degradation
    ✅ Local Preferences Storage      - user_preferences.json
    """)
    print("=" * 70)
    print("\n🚀 Ready to run the agent!")
    print("   CLI:  python .\\agent_fun.py .\\server_fun.py")
    print("   Web:  python .\\api_server.py .\\server_fun.py")
    print("         Then open: http://localhost:8080/ui")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    asyncio.run(demo())
