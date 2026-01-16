"""Submission demo script
Calls the tools directly and prints a single final response containing:
- weather, a book recommendation, a joke, and a dog image URL

Run: python submission_demo.py
"""
import json
import sys
import io

# Ensure UTF-8 on Windows consoles
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from server_fun import city_to_coords, get_weather, book_recs, random_joke, random_dog

def format_weather(w):
    if not w or w.get('error'):
        return 'Weather: unavailable'
    return f"It's {w.get('temperature')}°C with wind {w.get('windspeed')} km/h."

def main():
    city = 'Paris'
    print(f"Running submission demo for city: {city}\n")

    # Geocode
    geo = city_to_coords(city)
    if geo.get('error'):
        print(f"Geocoding error: {geo.get('error')}")
        return
    lat, lon = geo['latitude'], geo['longitude']

    # Weather
    weather = get_weather(lat, lon)

    # Book recommendations (use preferences if topic None)
    books = book_recs(topic=None, limit=1)

    # Joke
    joke = random_joke()

    # Dog image (try a few times if transient failure)
    dog = {}
    for attempt in range(3):
        dog = random_dog()
        if dog and dog.get('url'):
            break


    # Construct final aggregated response
    parts = []
    parts.append(f"Location: {city} ({lat}, {lon})")
    parts.append(format_weather(weather))

    if books.get('error'):
        parts.append(f"Book recommendation: unavailable ({books.get('error')})")
    else:
        results = books.get('results') or []
        if results:
            b = results[0]
            parts.append(f"Book recommendation: '{b.get('title')}' by {b.get('author')} ({b.get('year')})")
        else:
            parts.append("Book recommendation: none found")

    if joke.get('joke'):
        parts.append(f"Joke: {joke.get('joke')}")
    else:
        parts.append("Joke: unavailable")

    dog_url = dog.get('url') or dog.get('message')
    if dog_url:
        parts.append(f"Dog image: {dog_url}")
    else:
        parts.append("Dog image: unavailable")

    print("\n".join(parts))

if __name__ == '__main__':
    main()
