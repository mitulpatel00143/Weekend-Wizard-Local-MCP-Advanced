# 🚀 Weekend Wizard - Quick Start Guide

## Installation (One-Time)

```powershell
# Navigate to the project directory
cd "c:\Users\MitulPavashiya\OneDrive - ProductSquads Technolabs LLP\Desktop\weekend-wizard"

# Create and activate virtual environment (if needed)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

---

## Run Options

### 🎮 Option 1: Command-Line Agent (Interactive)
```powershell
python .\agent_fun.py .\server_fun.py
```

**Available Commands:**
```
/help               Show all commands
/show_config        View model settings
/set_temp 0.5       Set temperature (0.0-1.0)
/set_top_p 0.8      Set top_p (0.0-1.0)  
/set_genres mystery,sci-fi   Save favorite genres
/get_prefs          Show current preferences
exit                Quit the agent
```

**Example Interactions:**
```
You: What's the weather in Paris?
You: Plan a cozy weekend in New York with books
You: Tell me a joke
You: /set_temp 0.7
You: /set_genres mystery,history,science fiction
exit
```

---

### 🌐 Option 2: Web UI (Browser)
```powershell
python .\api_server.py .\server_fun.py
```

Then open your browser and visit:
```
http://localhost:8080/ui
```

**Features:**
- 💬 Beautiful chat interface
- 🎛️ Live parameter adjustment
- 🔧 Tool execution visualization
- 📝 Message history
- 🔄 Reset conversation anytime

---

### 🧪 Option 3: Run Demo
```powershell
python .\demo.py
```

Shows all features working with live output:
- City-to-coordinates conversion
- Weather retrieval
- User preferences management
- Book recommendations
- Jokes, trivia, dog images
- Retry logic in action

---

## 🧠 What Can It Do?

### Weather
```
"What's the weather in London?"
"How cold is Tokyo right now?"
```

### Book Recommendations
```
"Recommend mystery books"
"Suggest sci-fi books"
```

### Entertainment
```
"Tell me a joke"
"Show me a random dog"
"Give me a trivia question"
```

### Weekend Planning
```
"Plan a cozy Saturday in Paris with mystery books and a joke"
```

### Configuration
```
"/set_temp 0.8"          (More creative)
"/set_genres mystery,history"  (Save preferences)
"/show_config"           (View settings)
```

---

## 📊 Features Overview

| Feature | Status | Location |
|---------|--------|----------|
| City-to-Coordinates | ✅ NEW | Type "Paris" instead of coordinates |
| Retry Logic | ✅ NEW | Auto-retry with backoff |
| User Preferences | ✅ NEW | Save favorite genres |
| Model Tuning | ✅ NEW | Adjust temperature & top_p |
| Web UI | ✅ NEW | Beautiful browser interface |
| CLI Mode | ✅ Enhanced | More commands |
| Tool Chaining | ✅ Improved | Better heuristics |

---

## 🔧 System Requirements

- **Python:** 3.10 or higher
- **OS:** Windows (via PowerShell) or any OS with Python
- **RAM:** 2GB minimum (more if using Ollama)
- **Internet:** Required (for API calls)
- **Optional:** Ollama for better LLM responses

---

## 📦 Dependencies

All automatically installed via `pip install -r requirements.txt`:

```
mcp>=1.2           Model Context Protocol
requests           HTTP requests library  
ollama             LLM integration (optional)
aiohttp            HTTP API server
```

---

## 🆘 Troubleshooting

### "Module not found" errors
```powershell
# Make sure dependencies are installed
pip install -r requirements.txt

# Check if virtual environment is activated
.\.venv\Scripts\Activate.ps1
```

### "Cannot connect to API server"
```powershell
# Make sure API server is running
python .\api_server.py .\server_fun.py

# Check that port 8080 is available
# If not, you'll see an error message

# Try again after stopping the process
```

### "Network errors from tools"
- This is normal - retry logic will handle it
- Public APIs can temporarily rate-limit
- Try the request again in a few seconds

### Ollama not available
- This is fine! The agent works without it
- Uses a simple heuristic fallback
- Still calls all tools normally

---

## 📁 File Organization

```
weekend-wizard/
├── agent_fun.py           Main CLI agent
├── server_fun.py          MCP tools server
├── api_server.py          HTTP API server
├── ui.html                Web UI (browser)
├── demo.py                Feature demo
├── test_tools.py          Tool tests
├── run.ps1                Universal launcher
├── run_cli.ps1            CLI-only launcher
├── run_ui.ps1             Web UI launcher
├── requirements.txt       Python dependencies
├── user_preferences.json  User data (created after first use)
└── README_V2.md           Complete documentation
```

---

## 💡 Usage Patterns

### Pattern 1: Quick Question
```
python .\agent_fun.py .\server_fun.py
You: What's the weather in Paris?
You: exit
```

### Pattern 2: Weekend Planning
```
python .\agent_fun.py .\server_fun.py
You: Plan a cozy Saturday in Paris with mystery books and jokes
You: Show me a dog pic
You: /set_genres mystery,history
You: exit
```

### Pattern 3: Experimentation
```
python .\agent_fun.py .\server_fun.py
You: /set_temp 0.2
You: What should I do this weekend?
You: /set_temp 0.8
You: What should I do this weekend?
You: exit
```

### Pattern 4: Web UI Exploration
```
python .\api_server.py .\server_fun.py
# Open http://localhost:8080/ui in browser
# Try different temperature settings
# See tool execution in real-time
# Reset and start a new conversation
```

---

## 🎯 Next Steps

1. **Try the CLI:**
   ```powershell
   python .\agent_fun.py .\server_fun.py
   ```

2. **Try the Web UI:**
   ```powershell
   python .\api_server.py .\server_fun.py
   # Visit http://localhost:8080/ui
   ```

3. **Run the Demo:**
   ```powershell
   python .\demo.py
   ```

4. **Read the Full Docs:**
   - `README_V2.md` - Complete user guide
   - `FEATURES.md` - Technical details
   - `IMPLEMENTATION.md` - Implementation overview

---

## 🎉 That's It!

You're all set to use Weekend Wizard v2.0!

Questions? Check:
- README_V2.md for detailed documentation
- FEATURES.md for technical details
- Inline comments in the code

Enjoy! 🧙✨
