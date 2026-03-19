from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
import random
import uuid
from datetime import datetime
import uvicorn

# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(title="Dummy MCP Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================
# ROOT CHECK
# =========================================================

@app.get("/")
def root():
    return {"message": "Dummy MCP Server Running 🚀"}

# =========================================================
# MCP SERVER
#
# KEY FIX: Pass transport_security with DNS rebinding
# protection DISABLED. Without this, FastMCP auto-enables
# it when host="127.0.0.1", which rejects ngrok host headers
# and causes: ValueError: Request validation failed
# =========================================================

server = FastMCP(
    "dummy-mcp-server",
    host="0.0.0.0",          # ✅ must be 0.0.0.0, not 127.0.0.1
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False  # ✅ allows ngrok/any proxy host headers
    ),
)

# =========================================================
# TOOLS
# =========================================================

@server.tool()
def echo(message: str) -> dict:
    """Echo back the same message"""
    return {"echo": message}


@server.tool()
def get_time() -> dict:
    """Get current server time"""
    return {"time": datetime.now().isoformat()}


@server.tool()
def random_number(min: int = 1, max: int = 100) -> dict:
    """Generate a random number between min and max"""
    return {"number": random.randint(min, max)}


@server.tool()
def generate_uuid() -> dict:
    """Generate a unique UUID"""
    return {"uuid": str(uuid.uuid4())}


@server.tool()
def fake_weather(city: str) -> dict:
    """Get fake weather data for a city"""
    return {
        "city": city,
        "temperature": random.randint(20, 40),
        "condition": random.choice(["sunny", "cloudy", "rainy"]),
    }


@server.tool()
def calculator(expression: str) -> dict:
    """Evaluate a basic math expression (e.g. 2+2*5)"""
    try:
        result = eval(expression, {"__builtins__": {}})
        return {"result": result}
    except Exception:
        return {"error": "invalid expression"}


# =========================================================
# MOUNT MCP SSE APP
# /sse  → SSE connection endpoint
# /messages/ → message POST endpoint
# =========================================================

mcp_app = server.sse_app()
app.mount("/", mcp_app)

# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        proxy_headers=True,
        forwarded_allow_ips="*",
    )