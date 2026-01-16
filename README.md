# Weekend Wizard — Local MCP Agent

Weekend Wizard is a tiny, local AI assistant that helps answer "What should I do this weekend?" by calling small, no-key web APIs through a minimal MCP tools server.

This README is the canonical, single source of guidance for running and developing the project. It replaces any older README variants.

## Highlights
- City name geocoding (type a city instead of coordinates)
- Model tuning: adjust `temperature` and `top_p` at runtime
- User preferences stored locally in `user_preferences.json`
- Automatic retry/backoff for external HTTP calls
- Optional web UI served from `api_server.py`

## Quick Start (Windows PowerShell)
```powershell
cd "C:\Users\MitulPavashiya\OneDrive - ProductSquads Technolabs LLP\Desktop\weekend-wizard"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run Modes

CLI (interactive):
```powershell
python .\agent_fun.py .\server_fun.py
```

Web UI (browser):
```powershell
python .\api_server.py .\server_fun.py
# then open http://localhost:8080/ui
```

Demo (automated):
```powershell
python .\demo.py
```

## Commands (CLI)
- `/help` — show commands
- `/set_temp <0.0-1.0>` — set LLM temperature
- `/set_top_p <0.0-1.0>` — set top_p
- `/set_genres <csv>` — save favorite genres
- `/get_prefs` — show saved preferences
- `/show_config` — show current model config

## Important Files
- `server_fun.py` — MCP tools server (weather, books, joke, dog, trivia, geocoding, preferences)
- `agent_fun.py` — CLI/reasoning client (connects to the tools server)
- `api_server.py` — HTTP API for the web UI (uses `aiohttp`)
- `ui.html` — simple browser UI
- `demo.py` / `test_tools.py` — demos and quick tests
- `user_preferences.json` — local preferences store (created at runtime)

## Troubleshooting (common issues)
- If Open Library calls fail with SSL errors on Windows, install `certifi` and set `REQUESTS_CA_BUNDLE` in PowerShell for the session:
```powershell
pip install certifi
$env:REQUESTS_CA_BUNDLE = (python -c "import certifi;print(certifi.where())")
```
- If `ollama` is not installed, the agent falls back to a deterministic heuristic so tools still work.
- If web UI can't connect, confirm `api_server.py` is running and `aiohttp` is installed.

## Extending & Contributing
- Add new tools in `server_fun.py` using `@mcp.tool()`.
- Update the web UI in `ui.html` for new features.
- Tests/demos are in `test_tools.py` and `demo.py`.

If you'd like, I can add a short Windows helper that automates the `certifi` fix and venv activation.

# Weekend Wizard — Local MCP Agent v2.0

A tiny, local AI agent that helps answer "What should I do this weekend?" by calling small, no-key web APIs via an MCP tools server.

**New in v2.0:**
- ✨ **City-to-Coordinates tool** — Type city names instead of coordinates
- 🎛️ **Model parameter tuning** — Adjust temperature & top_p live
- 💾 **User preferences** — Save favorite genres, personalized recommendations
- 🔄 **Rate-limit backoff** — Automatic retry logic with exponential backoff
- 🌐 **Web UI with HTTP API** — Beautiful interface powered by REST API

## Contents
- `server_fun.py` — MCP tools server (weather, books, joke, dog, trivia, geocoding, preferences).
- `agent_fun.py` — CLI agent client (ReAct loop, Ollama LLM integration, stdio MCP client).
- `api_server.py` — HTTP API wrapper for the agent (aiohttp-based).
- `ui.html` — Web UI for the agent (works with `api_server.py`).
- `run.ps1` — PowerShell runner (CLI or UI mode).

## Prerequisites
- Python 3.10+
- PowerShell on Windows
- (Recommended) Ollama installed locally for LLM behavior

## Python Dependencies
```
mcp>=1.2
requests
ollama (optional)
aiohttp (for web UI)
```

## Quick Setup (Windows PowerShell)
```powershell
# 1) Create & activate virtualenv
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2) Install dependencies
pip install -r requirements.txt
```

## Ollama (Optional, Recommended)
- Install from https://ollama.com
- Pull a small model:
```powershell
ollama pull mistral:7b
```

## Run Modes

### CLI Mode (Command Line)
```powershell
.\run.ps1 cli
# or directly:
python .\agent_fun.py .\server_fun.py
```

**Example prompts:**
```
You: What's the weather in New York?
You: Plan a cozy Saturday in Paris
You: Tell me a joke
You: Book recommendations about mystery
You: /set_temp 0.5           (Change LLM temperature)
You: /set_genres mystery,sci-fi  (Update preferences)
You: /show_config            (View current settings)
You: /help                   (Show all commands)
```

### Web UI Mode (Browser)
```powershell
.\run.ps1 ui
# or directly:
python .\api_server.py .\server_fun.py
```

Then open: **http://localhost:8080/ui** in your browser

**Features:**
- Beautiful chat interface with real-time streaming
- Live model parameter adjustment (temperature, top_p)
- Tool execution visualization
- Suggestion prompts for quick testing
- Message history (can reset anytime)

## Available Tools

| Tool | Description | Example |
|------|-------------|---------|
| `city_to_coords(city)` | Convert city name to lat/lon via Open-Meteo geocoding | "Paris" → (48.8566, 2.3522) |
| `get_weather(lat, lon)` | Current weather via Open-Meteo | (40.7128, -74.0060) → temp, wind |
| `book_recs(topic, limit)` | Book recommendations via Open Library | "mystery" → book list |
| `random_joke()` | Random joke via JokeAPI (safe mode) | → "Why did..." |
| `random_dog()` | Random dog image via Dog CEO | → dog image URL |
| `trivia()` | Trivia question via Open Trivia DB | → multiple-choice question |
| `set_favorite_genres(genres)` | Save user genre preferences | "mystery,sci-fi" → saved |
| `get_preferences()` | Retrieve saved preferences | → current prefs |

## Architecture

### ReAct Agent Loop
The agent follows a ReAct (Reasoning + Acting) pattern:
1. **Reason** — Use LLM to decide which tool to call
2. **Act** — Execute the MCP tool
3. **Observe** — Receive tool output
4. **Repeat** — Decide if more tools needed or done

### HTTP API (for Web UI)
```
POST   /api/chat              Send message, get responses
GET    /api/tools             List available tools
GET    /api/config            Get model settings (temp, top_p)
POST   /api/config            Update temperature/top_p
POST   /api/reset             Clear chat history
GET    /ui                    Serve web UI
GET    /                      Serve web UI (alias)
```

### Rate-Limit Backoff & Retry
HTTP requests include automatic handling:
- **3 retry attempts** with exponential backoff (0.5s → 1s → 2s)
- **429 status code** (rate limit) detection
- **Timeout recovery** with automatic retry
- **Graceful degradation** on failure (returns error message)

### User Preferences
Saved locally in `user_preferences.json`:
```json
{
  "favorite_genres": ["mystery", "science fiction", "history"]
}
```

Used automatically in book recommendations when no topic specified:
```
You: Recommend some books
Agent: [Uses favorite_genres from preferences]
```

## Example Workflows

### Scenario 1: Weather Check (CLI)
```
You: What's the weather in London?
🤖 Agent:
  → Calling tool: city_to_coords with args={'city': 'London'}
  → Calling tool: get_weather with args={'latitude': 51.5074, 'longitude': -0.1278}
🤖 Agent:
  It's currently 12°C in London with a wind speed of 15 km/h.
  A bit chilly for outdoor activities, but perfect for museums and cafes!
```

### Scenario 2: Weekend Plan (Web UI)
**User:** "Plan a cozy Saturday in Paris with books and a joke"

**Agent steps:**
1. `city_to_coords("Paris")` → 48.8566, 2.3522
2. `get_weather(48.8566, 2.3522)` → 15°C, partly cloudy
3. `book_recs(topic=None, limit=3)` → uses favorite_genres
4. `random_joke()` → delivers a joke

**Response:** Combined plan with weather, book ideas, and joke

### Scenario 3: Model Parameter Tuning (CLI)
```
You: /set_temp 0.8
Agent: Temperature set to 0.8

You: /set_top_p 0.7
Agent: Top_P set to 0.7

You: Tell me something wild about weekend plans
🤖 Agent: [More creative, diverse response due to higher temperature]

You: /set_temp 0.2
Agent: Temperature set to 0.2

You: Tell me a simple plan
🤖 Agent: [More focused, deterministic response]
```

### Scenario 4: User Preferences (CLI)
```
You: /set_genres mystery,science fiction,history
Agent: Genres updated: ['mystery', 'science fiction', 'history']

You: Recommend some books
🤖 Agent:
  → Calling tool: book_recs with args={'topic': None, 'limit': 5}
  [Uses mystery as first favorite genre from preferences]
  → Recommends mystery books

You: /get_prefs
Agent:
  {
    "favorite_genres": ["mystery", "science fiction", "history"]
  }
```

## Fallback Behavior
If **Ollama is not available**, the agent uses a simple heuristic fallback that:
- Recognizes keywords (weather, books, joke, dog, trivia, cities)
- Extracts coordinates and city names with regex patterns
- Provides deterministic actions for tool calling
- Lets you test the entire tool loop without LLM

This means **the agent works even without Ollama** — useful for development and testing!

## Troubleshooting

### "Connection failed" in Web UI
- Make sure API server is running: `.\run.ps1 ui`
- Check that aiohttp is installed: `pip install aiohttp`
- Verify server is on http://localhost:8080

### Network errors from tools
- These APIs are public and sometimes rate-limit
- The agent will automatically retry with backoff
- Try again in a few seconds
- Check internet connection

### Ollama not found / LLM not available
- The agent will use fallback heuristic (still fully functional!)
- Install Ollama from https://ollama.com if you want LLM-powered decisions
- Run `ollama pull mistral:7b` to download model

### City not recognized
- Make sure spelling is correct (e.g., "New York" not "New Yorc")
- Use coordinates as backup: `40.7128, -74.0060` or ask for "weather at those coordinates"
- Some small towns may not be in the geocoding database

### "Unknown tool" error
- Make sure `server_fun.py` is running (spawned by agent)
- Verify tool is correctly decorated with `@mcp.tool()`
- Check tool name matches exactly

## Extending

### Add a new tool to `server_fun.py`
```python
@mcp.tool()
def my_new_tool(param: str) -> Dict[str, Any]:
    """Tool description for the agent."""
    try:
        # Your implementation
        return {"result": "..."}
    except Exception as e:
        return {"error": str(e)}
```

### Add a new API endpoint to `api_server.py`
```python
async def handle_my_endpoint(request: web.Request) -> web.Response:
    """New API endpoint."""
    data = await request.json()
    # Process request
    return web.json_response({"response": "..."})

# In create_app():
app.router.add_post('/api/my_endpoint', handle_my_endpoint)
```

### Customize the Web UI (`ui.html`)
- Modify CSS for styling
- Add new suggestion buttons
- Change colors and layout
- Add new features via JavaScript

## Notes
- All APIs used are **free and public** (no keys required)
- JokeAPI is set to safe-mode (no unsafe content)
- User preferences stored locally in `user_preferences.json`
- No data sent to external servers except direct API calls
- All processing happens on your local machine

## API Rate Limits
Typical limits (may vary):
- Open-Meteo: 10,000 requests/day
- Open Library: Generous, rarely hit
- JokeAPI: 150 requests/hour
- Dog CEO: Generous
- Open Trivia DB: Generous

The agent includes automatic backoff and retry logic to handle rate limiting gracefully.

## Performance Notes
- First LLM call may take 5-10s if Ollama model is cold
- Subsequent calls are faster as model stays in memory
- Web UI responds instantly to chat (tool calls are async)
- All tool API calls complete within 1-5 seconds typically

## License & Safety
- All APIs are free, no-key public APIs
- JokeAPI safe-mode prevents unsafe content
- Runs locally; no telemetry or tracking
- Source code fully visible and auditable
