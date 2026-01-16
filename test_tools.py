"""
Simple test script for Weekend Wizard Agent
Tests all the new features without needing interactive input
"""

import asyncio
import sys
from server_fun import (
    city_to_coords, get_weather, book_recs, random_joke, 
    random_dog, trivia, set_favorite_genres, get_preferences
)

async def test_tools():
    print("=" * 60)
    print("🧙 Weekend Wizard - Feature Test")
    print("=" * 60)
    
    # Test 1: city_to_coords
    print("\n1️⃣ Testing city_to_coords (NEW)")
    print("-" * 40)
    result = city_to_coords("New York")
    print(f"City: {result.get('city')}")
    print(f"Coordinates: ({result.get('latitude')}, {result.get('longitude')})")
    print(f"Country: {result.get('country')}")
    
    # Test 2: get_weather
    print("\n2️⃣ Testing get_weather")
    print("-" * 40)
    if not result.get('error'):
        weather = get_weather(result['latitude'], result['longitude'])
        print(f"Weather: {weather}")
    
    # Test 3: set and get preferences
    print("\n3️⃣ Testing User Preferences (NEW)")
    print("-" * 40)
    genres = "mystery,science fiction,history"
    result = set_favorite_genres(genres)
    print(f"Set genres: {result}")
    
    result = get_preferences()
    print(f"Current preferences: {result}")
    
    # Test 4: book_recs with no topic (uses preferences)
    print("\n4️⃣ Testing book_recs with preferences (NEW)")
    print("-" * 40)
    result = book_recs()  # Should use favorite genres
    print(f"Books found for: {result.get('topic')}")
    print(f"First 2 results:")
    for book in result.get('results', [])[:2]:
        print(f"  - {book.get('title')} by {book.get('author')}")
    
    # Test 5: random_joke
    print("\n5️⃣ Testing random_joke")
    print("-" * 40)
    result = random_joke()
    print(f"Joke: {result.get('joke')}")
    
    # Test 6: random_dog
    print("\n6️⃣ Testing random_dog")
    print("-" * 40)
    result = random_dog()
    print(f"Dog URL: {result.get('message', result)}")
    
    # Test 7: trivia
    print("\n7️⃣ Testing trivia")
    print("-" * 40)
    result = trivia()
    print(f"Question: {result.get('question')}")
    print(f"Options: {result.get('incorrect_answers')}")
    print(f"Correct: {result.get('correct_answer')}")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_tools())
