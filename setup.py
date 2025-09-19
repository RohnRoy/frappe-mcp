entry_points={
"console_scripts": [
"frappe-mcp= mcp_integration.mcp_stdio:main",
"frappe-mcp-http= mcp_integration.mcp_http:app", # for ASGI runners like uvicorn
],
},