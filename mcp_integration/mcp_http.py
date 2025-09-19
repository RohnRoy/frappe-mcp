import os
import frappe
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from .mcp_shared import mcp  # Import the MCP server
from .mcp_config import MCP_CONFIG

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown"""
    site_name = MCP_CONFIG["site"]

    # Change to sites directory so Frappe can find the site
    original_cwd = os.getcwd()
    os.chdir("sites")

    try:
        # Initialize Frappe
        frappe.init(site=site_name)
        frappe.connect()
        print(f"✅ Connected to Frappe site: {site_name}")
        yield
    finally:
        # Cleanup
        frappe.destroy()
        os.chdir(original_cwd)
        print("🔄 Frappe connection closed")

def create_app():
    """Create FastAPI application with MCP integration"""
    app = FastAPI(
        title="Frappe MCP Server",
        description="Model Context Protocol server for Frappe",
        version="1.0.0",
        lifespan=lifespan
    )

    @app.get("/")
    def root():
        return {
            "message": "Frappe MCP Server",
            "status": "running",
            "endpoints": {
                "/": "This endpoint",
                "/ping": "Health check",
                "/frappe/status": "Frappe connection status",
                "/mcp/info": "MCP server information",
                "/mcp/test_tool": "Test Frappe functionality (POST)"
            },
            "usage": {
                "get_doc": "POST /mcp/test_tool with {\"action\": \"get_doc\", \"doctype\": \"User\", \"name\": \"Administrator\"}",
                "query": "POST /mcp/test_tool with {\"action\": \"query\", \"sql\": \"SELECT name FROM `tabUser` LIMIT 5\"}"
            }
        }

    @app.get("/ping")
    def ping():
        return {"status": "ok", "site": MCP_CONFIG["site"]}

    @app.get("/frappe/status")
    def frappe_status():
        """Check Frappe connection status"""
        try:
            # Re-initialize Frappe for this request if needed
            site_name = MCP_CONFIG["site"]
            if not hasattr(frappe, 'local') or not getattr(frappe.local, 'site', None):
                frappe.init(site=site_name)
                frappe.connect()

            # Try a simple query
            result = frappe.db.sql("SELECT 1 as test", as_dict=True)

            return {
                "status": "ok",
                "site": frappe.local.site,
                "db_connected": True,
                "test_query": result
            }
        except Exception as e:
            return {"error": str(e), "type": type(e).__name__}

    # Add simple API endpoints for testing
    @app.get("/mcp/info")
    def mcp_info():
        """Get MCP server information"""
        return {
            "server_name": "Frappe MCP Server",
            "version": "1.0.0",
            "site": MCP_CONFIG["site"],
            "status": "running"
        }

    @app.post("/mcp/test_tool")
    async def test_tool(request: dict):
        """Test calling a Frappe function directly"""
        try:
            # Ensure Frappe is initialized for this request
            site_name = MCP_CONFIG["site"]
            if not hasattr(frappe, 'local') or not getattr(frappe.local, 'site', None):
                frappe.init(site=site_name)
                frappe.connect()

            # Test getting a document
            if request.get("action") == "get_doc":
                doctype = request.get("doctype", "User")
                name = request.get("name", "Administrator")
                doc = frappe.get_doc(doctype, name)
                return {"result": doc.as_dict()}

            # Test running a query
            elif request.get("action") == "query":
                sql = request.get("sql", "SELECT name FROM `tabUser` LIMIT 5")
                result = frappe.db.sql(sql, as_dict=True)
                return {"result": result}

            else:
                return {"error": "Unknown action. Use 'get_doc' or 'query'"}

        except Exception as e:
            return {"error": str(e), "type": type(e).__name__}

    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=MCP_CONFIG["http_host"],
        port=MCP_CONFIG["http_port"],
        log_level="debug" if MCP_CONFIG["debug"] else "info"
    )
