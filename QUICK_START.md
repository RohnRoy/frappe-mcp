# Frappe MCP Integration - Quick Start Guide

## 🚀 Ready to Use!

Your Frappe MCP integration is now fully configured and ready to use with Claude Desktop.

## ✅ What's Been Set Up

### 1. **MCP Server Files**
- ✅ `mcp_http.py` - HTTP server for web access
- ✅ `mcp_stdio.py` - STDIO server for Claude Desktop
- ✅ `mcp_shared.py` - Shared tools and resources
- ✅ `mcp_config.py` - Configuration management

### 2. **Bench Integration**
- ✅ Added to `Procfile` - runs with `bench start`
- ✅ Configured for site: `mcp.local`
- ✅ HTTP server on port: `3333`

### 3. **Claude Desktop Integration**
- ✅ Configuration file created: `~/.config/Claude/claude_desktop_config.json`
- ✅ Backup of existing config created
- ✅ STDIO server configured for direct connection

## 🎯 How to Use

### Start the Servers

```bash
# Option 1: Start everything with bench (recommended)
bench start

# Option 2: HTTP server only
FRAPPE_SITE=mcp.local ./env/bin/python -m mcp_integration.mcp_http

# Option 3: STDIO server for testing
FRAPPE_SITE=mcp.local ./env/bin/python -m mcp_integration.mcp_stdio
```

### Use with Claude Desktop

1. **Restart Claude Desktop** (important!)
2. **Open a new conversation**
3. **Start asking questions about your Frappe data**

### Example Queries for Claude Desktop

```
# Basic queries
"Show me the Administrator user details"
"How many users are in the system?"
"List the last 5 users created"

# Data analysis
"Show me all users with gmail addresses"
"What are the different user types in the system?"
"Show me user creation trends"

# Document operations
"Create a new user with email test@example.com and name Test User"
"Update the user test@example.com to set mobile number to +1234567890"
"Show me all inactive users"
```

## 🛠️ Available Tools

### 1. **get_doc**
- **Purpose**: Fetch any document by doctype and name
- **Example**: "Get the User document for Administrator"

### 2. **insert_doc**
- **Purpose**: Create new documents
- **Example**: "Create a new User with email john@example.com"

### 3. **update_doc**
- **Purpose**: Update existing documents
- **Example**: "Update user john@example.com to set first_name to John"

### 4. **db_query** (via resources)
- **Purpose**: Run custom SQL queries
- **Example**: "Show me all users created in the last 7 days"

## 🌐 HTTP API Endpoints

When using the HTTP server (`bench start` or standalone):

```bash
# Health check
curl http://localhost:3333/ping

# API documentation
curl http://localhost:3333/

# Frappe status
curl http://localhost:3333/frappe/status

# Test Frappe functionality
curl -X POST http://localhost:3333/mcp/test_tool \
  -H "Content-Type: application/json" \
  -d '{"action": "query", "sql": "SELECT name, full_name FROM `tabUser` LIMIT 3"}'
```

## 🔧 Configuration

### Environment Variables
```bash
export FRAPPE_SITE=mcp.local        # Your site name
export MCP_HTTP_PORT=3333            # HTTP server port
export MCP_DEBUG=true                # Enable debug mode
```

### Claude Desktop Config Location
- **Linux**: `~/.config/Claude/claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

## 🚨 Troubleshooting

### Claude Desktop Not Working?

**Common Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'sites'`

**Fixed!** ✅ The STDIO server has been updated to handle directory paths correctly.

1. **Restart Claude Desktop** (most important step!)
2. **Run the test script**:
   ```bash
   python3 test_mcp_connection.py
   ```
3. **Check config file exists**:
   ```bash
   cat ~/.config/Claude/claude_desktop_config.json
   ```
4. **Test STDIO server manually**:
   ```bash
   FRAPPE_SITE=mcp.local ./env/bin/python -m mcp_integration.mcp_stdio
   ```
5. **Check Claude Desktop settings** for MCP server status

### HTTP Server Issues?

1. **Check if running**:
   ```bash
   curl http://localhost:3333/ping
   ```
2. **Check logs**:
   ```bash
   bench start  # Look for MCP server logs
   ```
3. **Test standalone**:
   ```bash
   FRAPPE_SITE=mcp.local ./env/bin/python -m mcp_integration.mcp_http
   ```

### Site Not Found?

1. **Verify site exists**:
   ```bash
   ls sites/mcp.local/
   ```
2. **Check environment variable**:
   ```bash
   echo $FRAPPE_SITE
   ```
3. **Try with different site**:
   ```bash
   FRAPPE_SITE=your-actual-site-name ./env/bin/python -m mcp_integration.mcp_http
   ```

## 📚 Documentation

- **Complete Guide**: `README_MCP_SETUP.md`
- **API Reference**: See HTTP endpoints section in README
- **Configuration**: `mcp_config.py` file

## 🎉 Success Indicators

You'll know everything is working when:

- ✅ `bench start` shows MCP server starting
- ✅ `curl http://localhost:3333/ping` returns `{"status": "ok"}`
- ✅ Claude Desktop shows MCP server connected in settings
- ✅ You can ask Claude questions about your Frappe data
- ✅ Claude can create, read, and update Frappe documents

## 🔄 Next Steps

1. **Restart Claude Desktop** if you haven't already
2. **Test with simple queries** like "How many users are in the system?"
3. **Explore your data** with natural language queries
4. **Create and update documents** through Claude
5. **Build custom reports** using the query functionality

---

**🎊 Congratulations! Your Frappe MCP integration is ready to use!**

Start by asking Claude Desktop: *"Show me the Administrator user details"* to test the connection.
