# MCP Integration Configuration
import os

# Default configuration
MCP_CONFIG = {
    "site": os.environ.get("FRAPPE_SITE", "mcp.local"),
    "http_host": os.environ.get("MCP_HTTP_HOST", "0.0.0.0"),
    "http_port": int(os.environ.get("MCP_HTTP_PORT", "3333")),
    "server_name": os.environ.get("MCP_SERVER_NAME", "Frappe MCP Server"),
    "debug": os.environ.get("MCP_DEBUG", "false").lower() == "true",
}
