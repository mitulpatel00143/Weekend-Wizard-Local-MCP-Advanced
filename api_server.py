"""HTTP API Server for Weekend Wizard Agent.

Provides a REST API that wraps the MCP agent, allowing web UI to communicate
with the agent via HTTP instead of stdio.
"""

import asyncio
import json
import sys
from typing import Dict, Any, List
from contextlib import AsyncExitStack
from aiohttp import web
import aiohttp

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Agent state
agent_session = None
agent_tools = {}
agent_history = []

SYSTEM = (
    "You are a cheerful weekend helper. You can call MCP tools.\n"
    "Decide step-by-step (ReAct). If you need a tool, output ONLY JSON:\n"
    '{"action":"","args":{...}}\n'
    "If you can answer, output ONLY JSON:\n"
    '{"action":"final","answer":"..."}\n'
)

# Try to import ollama
try:
    from ollama import chat
    _OLLAMA_AVAILABLE = True
except Exception:
    chat = None
    _OLLAMA_AVAILABLE = False

MODEL_CONFIG = {
    "temperature": 0.2,
    "top_p": 0.9,
}


def llm_json(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """Call LLM to get a JSON decision."""
    if _OLLAMA_AVAILABLE:
        try:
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
                fix = chat(
                    model="mistral:7b",
                    messages=[
                        {"role": "system", "content": "Return ONLY valid JSON."},
                        {"role": "user", "content": txt}
                    ],
                    options={"temperature": 0}
                )
                return json.loads(fix["message"]["content"])
        except Exception as e:
            print(f"Ollama error (using fallback): {e}")
            return {
                "action": "final",
                "answer": "I'm using fallback mode. Tell me: what city or coordinates for weather? Any other interests?"
            }
    
    # Fallback heuristic
    return {
        "action": "final",
        "answer": "Using fallback mode. Try asking: 'weather in Paris', 'books about mystery', 'joke', 'trivia', or 'dog pic'"
    }


async def init_agent(server_path: str):
    """Initialize the MCP agent connection."""
    global agent_session, agent_tools, agent_history
    
    exit_stack = AsyncExitStack()
    stdio = await exit_stack.enter_async_context(
        stdio_client(StdioServerParameters(command="python", args=[server_path]))
    )
    r_in, w_out = stdio
    agent_session = await exit_stack.enter_async_context(ClientSession(r_in, w_out))
    await agent_session.initialize()
    
    tools = (await agent_session.list_tools()).tools
    agent_tools = {t.name: t for t in tools}
    agent_history = [{"role": "system", "content": SYSTEM}]


# ---- HTTP Handlers ----
async def handle_chat(request: web.Request) -> web.Response:
    """Handle chat messages."""
    try:
        data = await request.json()
        user_msg = data.get("message", "").strip()
        
        if not user_msg:
            return web.json_response({"error": "Empty message"}, status=400)
        
        agent_history.append({"role": "user", "content": user_msg})
        
        # Run agent loop
        responses = []
        for step in range(6):
            decision = llm_json(agent_history)
            
            if decision.get("action") == "final":
                answer = decision.get("answer", "")
                responses.append({"type": "final", "content": answer})
                agent_history.append({"role": "assistant", "content": answer})
                break
            
            tname = decision.get("action")
            args = decision.get("args", {})
            
            if tname not in agent_tools:
                responses.append({"type": "error", "content": f"Unknown tool: {tname}"})
                agent_history.append({"role": "assistant", "content": f"Unknown tool: {tname}"})
                break
            
            responses.append({"type": "tool_call", "tool": tname, "args": args})
            
            try:
                result = await agent_session.call_tool(tname, args)
                payload = None
                try:
                    if result.content:
                        payload = result.content[0].text
                except Exception:
                    pass
                if payload is None:
                    try:
                        payload = result.model_dump_json()
                    except Exception:
                        payload = json.dumps(result, default=str)
                
                obs_text = f"[tool:{tname}] {payload}"
                agent_history.append({"role": "assistant", "content": obs_text})
            except Exception as e:
                error_text = f"Tool execution error: {e}"
                agent_history.append({"role": "assistant", "content": error_text})
                responses.append({"type": "error", "content": error_text})
        
        return web.json_response({
            "status": "success",
            "responses": responses,
            "history_length": len(agent_history)
        })
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)


async def handle_reset(request: web.Request) -> web.Response:
    """Reset conversation history."""
    global agent_history
    agent_history = [{"role": "system", "content": SYSTEM}]
    return web.json_response({"status": "success", "message": "History reset"})


async def handle_config(request: web.Request) -> web.Response:
    """Get or set model configuration."""
    if request.method == "GET":
        return web.json_response(MODEL_CONFIG)
    elif request.method == "POST":
        data = await request.json()
        if "temperature" in data:
            MODEL_CONFIG["temperature"] = data["temperature"]
        if "top_p" in data:
            MODEL_CONFIG["top_p"] = data["top_p"]
        return web.json_response({"status": "success", "config": MODEL_CONFIG})


async def handle_tools(request: web.Request) -> web.Response:
    """List available tools."""
    tools_list = list(agent_tools.keys())
    return web.json_response({"tools": tools_list})


async def handle_ui(request: web.Request) -> web.Response:
    """Serve the web UI."""
    return web.FileResponse("ui.html")


async def cleanup(app):
    """Cleanup on shutdown."""
    pass


async def create_app(server_path: str):
    """Create the web application."""
    await init_agent(server_path)
    
    app = web.Application()
    app.router.add_post('/api/chat', handle_chat)
    app.router.add_post('/api/reset', handle_reset)
    app.router.add_get('/api/config', handle_config)
    app.router.add_post('/api/config', handle_config)
    app.router.add_get('/api/tools', handle_tools)
    app.router.add_get('/ui', handle_ui)
    app.router.add_get('/', handle_ui)
    app.on_cleanup.append(cleanup)
    
    return app


if __name__ == "__main__":
    server_path = sys.argv[1] if len(sys.argv) > 1 else "server_fun.py"
    app = asyncio.run(create_app(server_path))
    web.run_app(app, host="localhost", port=8080)
