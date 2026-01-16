import asyncio, json, sys, re, os
from typing import Dict, Any, List, Optional
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Try to import ollama; if not available we'll use a small stub fallback
try:
    from ollama import chat
    _OLLAMA_AVAILABLE = True
except Exception:
    chat = None
    _OLLAMA_AVAILABLE = False

SYSTEM = (
    "You are a cheerful weekend helper. You can call MCP tools.\n"
    "Decide step-by-step (ReAct). If you need a tool, output ONLY JSON:\n"
    '{"action":"","args":{...}}\n'
    "If you can answer, output ONLY JSON:\n"
    '{"action":"final","answer":"..."}\n'
)

# Model Configuration
MODEL_CONFIG = {
    "temperature": 0.2,  # Lower = more deterministic
    "top_p": 0.9,         # Nucleus sampling
}

# Commands for configuration
HELP_TEXT = """
Available commands:
  /set_temp <value>    - Set LLM temperature (0.0-1.0, default 0.2)
  /set_top_p <value>   - Set LLM top_p (0.0-1.0, default 0.9)
  /set_genres <list>   - Set favorite genres (comma-separated)
  /get_prefs           - Show current preferences
  /show_config         - Show current model config
  /help                - Show this help
"""


def llm_json(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """Call Ollama to get a JSON decision. If Ollama isn't available, use a small heuristic stub.

    The function always returns a parsed JSON object (or raises if malformed).
    Uses configurable temperature and top_p parameters.
    """
    if _OLLAMA_AVAILABLE:
        resp = chat(
            model="mistral:7b",
            messages=messages,
            options={
                "temperature": MODEL_CONFIG["temperature"],
                "top_p": MODEL_CONFIG["top_p"]
            }
        )
        txt = resp["message"]["content"]
        try:
            return json.loads(txt)
        except Exception:
            # force JSON if model drifted
            fix = chat(
                model="mistral:7b",
                messages=[
                    {"role": "system", "content": "Return ONLY valid JSON."},
                    {"role": "user", "content": txt}
                ],
                options={"temperature": 0}
            )
            return json.loads(fix["message"]["content"])

    # Fallback stub: simple heuristic-based action selection so lab logic can be exercised without Ollama.
    last_user = None
    for m in reversed(messages):
        if m.get("role") == "user":
            last_user = m.get("content", "")
            break
    if not last_user:
        return {"action": "final", "answer": "I need a prompt to help plan your weekend."}

    txt = last_user.lower()
    # find coordinates like 40.7128, -74.0060
    coord_match = re.search(r"(-?\d+\.\d+)\s*,\s*(-?\d+\.\d+)", last_user)
    
    # Check for city name (e.g., "New York", "London")
    city_match = re.search(r"(?:in|at|near|city|location|place)\s+([A-Z][a-zA-Z\s-]+)", last_user)
    
    if "trivia" in txt:
        return {"action": "trivia", "args": {}}
    
    if "temperature" in txt or "temp" in txt or ("weather" in txt and (coord_match or city_match)):
        if city_match:
            city = city_match.group(1).strip()
            return {"action": "city_to_coords", "args": {"city": city}}
        elif coord_match:
            lat = float(coord_match.group(1))
            lon = float(coord_match.group(2))
            return {"action": "get_weather", "args": {"latitude": lat, "longitude": lon}}
        else:
            return {"action": "final", "answer": "Please include coordinates (lat, lon) or a city name for weather."}
    
    if "book" in txt or "books" in txt or "read" in txt:
        # try to pick topic after 'about' or use preferences
        topic_match = re.search(r"about ([\w\s-]+)", last_user, re.IGNORECASE)
        topic = topic_match.group(1).strip() if topic_match else None
        return {"action": "book_recs", "args": {"topic": topic, "limit": 3} if topic else {"args": {"limit": 3}}}
    
    if "joke" in txt:
        return {"action": "random_joke", "args": {}}
    
    if "dog" in txt or "puppy" in txt:
        return {"action": "random_dog", "args": {}}

    # If user asked for a plan with location and topics, try to chain multiple calls
    if (coord_match or city_match) and ("plan" in txt or "cozy" in txt or "weekend" in txt):
        if city_match:
            city = city_match.group(1).strip()
            return {"action": "city_to_coords", "args": {"city": city}}
        elif coord_match:
            lat = float(coord_match.group(1))
            lon = float(coord_match.group(2))
            return {"action": "get_weather", "args": {"latitude": lat, "longitude": lon}}

    # default final
    return {"action": "final", "answer": "I can help plan your weekend — tell me a location (city or lat,lon) and any themes (books, trivia, dog, joke)."}


def handle_command(cmd: str, session_tools: Dict[str, Any]) -> Optional[str]:
    """Handle special commands like /set_temp, /set_genres, etc."""
    parts = cmd.split()
    if not parts:
        return None
    
    cmd_name = parts[0].lower()
    
    if cmd_name == "/help":
        return HELP_TEXT
    
    elif cmd_name == "/show_config":
        return f"Current Model Config:\n  Temperature: {MODEL_CONFIG['temperature']}\n  Top_P: {MODEL_CONFIG['top_p']}"
    
    elif cmd_name == "/set_temp" and len(parts) > 1:
        try:
            temp = float(parts[1])
            if 0.0 <= temp <= 1.0:
                MODEL_CONFIG["temperature"] = temp
                return f"Temperature set to {temp}"
            else:
                return "Temperature must be between 0.0 and 1.0"
        except ValueError:
            return "Invalid temperature value"
    
    elif cmd_name == "/set_top_p" and len(parts) > 1:
        try:
            top_p = float(parts[1])
            if 0.0 <= top_p <= 1.0:
                MODEL_CONFIG["top_p"] = top_p
                return f"Top_P set to {top_p}"
            else:
                return "Top_P must be between 0.0 and 1.0"
        except ValueError:
            return "Invalid top_p value"
    
    elif cmd_name == "/set_genres" and len(parts) > 1:
        genres = " ".join(parts[1:])
        # Call the set_favorite_genres tool
        if "set_favorite_genres" in session_tools:
            result = asyncio.run(session_tools["set_favorite_genres"](genres))
            return f"Genres updated: {result}"
        return "Could not update genres"
    
    elif cmd_name == "/get_prefs":
        if "get_preferences" in session_tools:
            result = asyncio.run(session_tools["get_preferences"]())
            return f"Current preferences:\n{json.dumps(result, indent=2)}"
        return "Could not retrieve preferences"
    
    return None


async def main():
    server_path = sys.argv[1] if len(sys.argv) > 1 else "server_fun.py"
    exit_stack = AsyncExitStack()
    stdio = await exit_stack.enter_async_context(
        stdio_client(StdioServerParameters(command="python", args=[server_path]))
    )
    r_in, w_out = stdio
    session = await exit_stack.enter_async_context(ClientSession(r_in, w_out))
    await session.initialize()

    tools = (await session.list_tools()).tools
    tool_index = {t.name: t for t in tools}
    print("=" * 60)
    print("🧙 Weekend Wizard Agent Started!")
    print("=" * 60)
    print("Connected tools:", ", ".join(list(tool_index.keys())))
    print("\nType /help for available commands.")
    print("=" * 60)

    history = [{"role": "system", "content": SYSTEM}]
    try:
        while True:
            user = input("\nYou: ").strip()
            if not user or user.lower() in {"exit", "quit"}:
                break
            
            # Handle special commands
            if user.startswith("/"):
                result = handle_command(user, tool_index)
                if result:
                    print(f"\nAgent:\n{result}\n")
                continue
            
            history.append({"role": "user", "content": user})

            for step in range(6):  # safety loop for tool chaining
                decision = llm_json(history)

                if decision.get("action") == "final":
                    answer = decision.get("answer", "")

                    # one-shot reflection via Ollama if available
                    if _OLLAMA_AVAILABLE:
                        reflect = chat(
                            model="mistral:7b",
                            messages=[
                                {"role": "system", "content": "Check for mistakes or missing tool calls. If fine, reply 'looks good'; else give corrected answer."},
                                {"role": "user", "content": answer}
                            ],
                            options={"temperature": 0}
                        )
                        if reflect["message"]["content"].strip().lower() != "looks good":
                            answer = reflect["message"]["content"]

                    print("\n🤖 Agent:")
                    print(answer)
                    history.append({"role": "assistant", "content": answer})
                    break

                tname = decision.get("action")
                args = decision.get("args", {})
                if tname not in tool_index:
                    msg = f"(unknown tool {tname})"
                    print("Agent:", msg)
                    history.append({"role": "assistant", "content": msg})
                    break

                print(f"  → Calling tool: {tname} with args={args}")
                result = await session.call_tool(tname, args)
                # try to extract a readable payload
                payload = None
                try:
                    if result.content:
                        # many mcp tool results expose text in content
                        payload = result.content[0].text
                except Exception:
                    payload = None
                if payload is None:
                    try:
                        payload = result.model_dump_json()
                    except Exception:
                        try:
                            payload = json.dumps(result, default=str)
                        except Exception:
                            payload = str(result)

                # store the observation and continue the loop so LLM can decide next step
                obs_text = f"[tool:{tname}] {payload}"
                history.append({"role": "assistant", "content": obs_text})

    finally:
        await exit_stack.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting.")
