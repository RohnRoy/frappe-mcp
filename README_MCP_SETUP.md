# Frappe MCP Integration - Complete Setup Guide

This guide provides complete instructions for setting up and using the Model Context Protocol (MCP) integration with Frappe Framework, enabling AI assistants like Claude Desktop to interact directly with your Frappe data.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Running the Server](#running-the-server)
6. [Claude Desktop Integration](#claude-desktop-integration)
7. [Available Tools](#available-tools)
8. [Usage Examples](#usage-examples)
9. [API Reference](#api-reference)
10. [Troubleshooting](#troubleshooting)
11. [Security Considerations](#security-considerations)

## Overview

The Frappe MCP Integration provides two ways to connect AI assistants to your Frappe data:

- **STDIO Transport**: Direct connection for desktop clients like Claude Desktop
- **HTTP Transport**: Web API for browser-based or remote access

### Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Claude        │    │   MCP Server     │    │   Frappe        │
│   Desktop       │◄──►│   (STDIO/HTTP)   │◄──►│   Framework     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Prerequisites

### System Requirements

- **Frappe Framework**: Version 13+ (tested with v15)
- **Python**: 3.8+ with virtual environment
- **Node.js**: 14+ (for Frappe)
- **Database**: MariaDB/MySQL
- **OS**: Linux, macOS, or Windows

### Required Python Packages

The following packages are automatically installed:

```bash
mcp>=1.0.0
fastapi>=0.100.0
uvicorn>=0.20.0
starlette>=0.27.0
```

## Installation

### Step 1: Navigate to Frappe Bench

```bash
cd /path/to/your/frappe-bench
```

### Step 2: Install MCP Dependencies

```bash
# Install MCP server framework
./env/bin/pip install mcp

# Install FastAPI for HTTP server
./env/bin/pip install fastapi uvicorn

# Install additional dependencies if needed
./env/bin/pip install starlette
```

### Step 3: Verify Installation

```bash
# Check if MCP integration exists
ls apps/mcp_integration/

# Verify Python packages
./env/bin/pip list | grep -E "(mcp|fastapi|uvicorn)"
```

## Configuration

### Environment Variables

Configure the MCP server using environment variables:

```bash
# Required: Frappe site to connect to
export FRAPPE_SITE=your-site-name

# Optional: HTTP server settings
export MCP_HTTP_HOST=0.0.0.0        # Default: 0.0.0.0
export MCP_HTTP_PORT=3333            # Default: 3333
export MCP_SERVER_NAME="My MCP"      # Default: Frappe MCP Server
export MCP_DEBUG=true                # Default: false
```

### Site Configuration

Ensure your Frappe site is properly configured:

```bash
# Check site exists
ls sites/your-site-name/

# Verify site configuration
cat sites/your-site-name/site_config.json
```

## Running the Server

### Option 1: With Bench (Recommended)

The MCP server is integrated into the Procfile and starts automatically:

```bash
# Start all services including MCP
bench start

# Check if MCP server is running
curl http://localhost:3333/ping
```

### Option 2: Standalone HTTP Server

```bash
# Run HTTP server directly
FRAPPE_SITE=your-site-name ./env/bin/python -m mcp_integration.mcp_http

# Server will be available at http://localhost:3333
```

### Option 3: Standalone STDIO Server

```bash
# Run STDIO server for testing
FRAPPE_SITE=your-site-name ./env/bin/python -m mcp_integration.mcp_stdio
```

## Claude Desktop Integration

### Automatic Setup (Recommended)

1. **Run the setup script**:
   ```bash
   python3 setup_claude_desktop.py
   ```

2. **Restart Claude Desktop**

3. **Verify connection** in a new Claude conversation

### Manual Setup

1. **Find Claude Desktop config location**:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. **Add MCP server configuration**:
   ```json
   {
     "mcpServers": {
       "frappe-mcp": {
         "command": "/path/to/frappe-bench/env/bin/python",
         "args": ["-m", "mcp_integration.mcp_stdio"],
         "cwd": "/path/to/frappe-bench",
         "env": {
           "FRAPPE_SITE": "your-site-name"
         }
       }
     }
   }
   ```

3. **Restart Claude Desktop**

### Verification

In Claude Desktop, you should see:
- MCP server connection status in settings
- Available tools in the conversation interface
- Ability to query Frappe data directly

## Available Tools

### 1. get_doc
Fetch a document by doctype and name.

**Parameters**:
- `doctype` (string): The DocType name
- `name` (string): The document name/ID

**Example**:
```
Get the User document for Administrator
```

### 2. insert_doc
Create a new document.

**Parameters**:
- `doctype` (string): The DocType name
- `data` (object): Document data as key-value pairs

**Example**:
```
Create a new User with email "test@example.com" and first name "Test"
```

### 3. update_doc
Update an existing document.

**Parameters**:
- `doctype` (string): The DocType name
- `name` (string): The document name/ID
- `updates` (object): Fields to update as key-value pairs

**Example**:
```
Update the User "test@example.com" to set first_name to "Updated"
```

### 4. db_query
Execute a database query.

**Parameters**:
- `query` (string): SQL query to execute
- `values` (array, optional): Query parameters

**Example**:
```
Show me all users created in the last 7 days
```

## Usage Examples

### Basic Queries

```
# Get user information
"Show me details for the Administrator user"

# List recent documents
"List the last 10 users created"

# Search functionality
"Find all users with gmail addresses"
```

### Data Analysis

```
# Count records
"How many users are in the system?"

# Aggregate data
"Show me user creation trends by month"

# Complex queries
"List all active users with their roles"
```

### Document Management

```
# Create documents
"Create a new user with email john@example.com"

# Update documents
"Update user john@example.com to set mobile number to +1234567890"

# Bulk operations
"Show me all inactive users and their last login dates"
```

## API Reference

### HTTP Endpoints

When running the HTTP server, these endpoints are available:

#### GET /
Returns API documentation and available endpoints.

#### GET /ping
Health check endpoint.

**Response**:
```json
{
  "status": "ok",
  "site": "your-site-name"
}
```

#### GET /frappe/status
Detailed Frappe connection status.

**Response**:
```json
{
  "status": "ok",
  "site": "your-site-name",
  "db_connected": true,
  "test_query": [{"test": 1}]
}
```

#### POST /mcp/test_tool
Test Frappe functionality directly.

**Request Body**:
```json
{
  "action": "get_doc",
  "doctype": "User",
  "name": "Administrator"
}
```

**Response**:
```json
{
  "result": {
    "name": "Administrator",
    "email": "admin@example.com",
    ...
  }
}
```

### Configuration Reference

#### MCP_CONFIG Dictionary

```python
{
    "site": "mcp.local",              # Frappe site name
    "http_host": "0.0.0.0",           # HTTP server host
    "http_port": 3333,                # HTTP server port
    "server_name": "Frappe MCP",      # Server display name
    "debug": False                    # Debug mode
}
```

## Troubleshooting

### Common Issues

#### 1. "Site does not exist" Error

**Problem**: Frappe can't find the specified site.

**Solution**:
```bash
# Check site exists
ls sites/your-site-name/

# Verify FRAPPE_SITE environment variable
echo $FRAPPE_SITE

# Try with full path
FRAPPE_SITE=your-site-name ./env/bin/python -m mcp_integration.mcp_http
```

#### 2. Port Already in Use Errors

**Problem**: `bench start` fails with "Address already in use" errors.

**Common Errors**:
- `Redis queue`: Port 11004 already in use
- `Redis cache`: Port 13004 already in use
- `MCP server`: Port 3333 already in use
- `Web server`: Port 8004 already in use

**Solution**:
```bash
# Find processes using the ports
ss -tlnp | grep -E "(11004|13004|3333|8004)"

# Kill the conflicting processes (replace PID with actual process ID)
kill <PID>

# Or kill all Redis processes
pkill redis-server

# Then try bench start again
bench start
```

**Alternative**: Use different ports by setting environment variables:
```bash
export MCP_HTTP_PORT=3334  # For MCP server
bench serve --port 8005    # For web server (modify Procfile)
```

#### 3. Scheduler Service Causing Startup Failures

**Problem**: `bench start` fails because `schedule.1 stopped (rc=0)` immediately, causing all services to shut down.

**Symptoms**:
- All services start successfully
- `schedule.1 stopped (rc=0)` appears in logs
- All other services get SIGTERM and shut down

**Solution**: Disable the scheduler for development (it's not essential for MCP functionality):

```bash
# Edit Procfile to comment out the scheduler
# schedule: bench schedule  # Disabled for development
```

**Why this works**:
- The scheduler is primarily for production cron jobs
- MCP server and web development work fine without it
- Background workers still process queued jobs
- You can run scheduler manually when needed: `bench --site your-site schedule`

**Alternative**: Run scheduler in a separate terminal if needed:
```bash
# In a separate terminal
bench --site mcp.local schedule
```

#### 2. Import Errors

**Problem**: Missing Python packages.

**Solution**:
```bash
# Install missing packages
./env/bin/pip install mcp fastapi uvicorn

# Verify installation
./env/bin/pip list | grep mcp
```

#### 3. Claude Desktop Not Connecting

**Problem**: Claude Desktop can't connect to MCP server.

**Common Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'sites'`

**Root Cause**: Claude Desktop starts the MCP server from `/usr/lib/claude-desktop` instead of the frappe-bench directory, even with `cwd` set in config.

**✅ FIXED**: The STDIO server now automatically detects the frappe-bench directory using multiple methods:

1. **Automatic Detection**: Checks current directory, script location, and fallback paths
2. **No manual intervention needed**: Works regardless of where Claude Desktop starts the process

**Solution**:
1. **Use the restart script** (recommended):
   ```bash
   python3 restart_claude_desktop.py
   ```

2. **Ensure the `cwd` (working directory) is set correctly**:
   ```json
   {
     "mcpServers": {
       "frappe-mcp": {
         "command": "/path/to/frappe-bench/env/bin/python",
         "args": ["-m", "mcp_integration.mcp_stdio"],
         "cwd": "/path/to/frappe-bench",
         "env": {"FRAPPE_SITE": "your-site-name"}
       }
     }
   }
   ```

3. **Test STDIO server manually from frappe-bench directory**:
   ```bash
   cd /path/to/frappe-bench
   FRAPPE_SITE=your-site-name ./env/bin/python -m mcp_integration.mcp_stdio
   ```

4. **Check Claude Desktop logs** for detailed error messages

5. **Restart Claude Desktop** after making configuration changes

#### 4. Database Connection Issues

**Problem**: "Database not connected" errors.

**Solution**:
```bash
# Check Frappe site status
bench --site your-site-name console

# In console, test connection:
>>> import frappe
>>> frappe.db.sql("SELECT 1")
```

#### 5. Permission Errors

**Problem**: Access denied or permission errors.

**Solution**:
```bash
# Check file permissions
ls -la apps/mcp_integration/

# Fix permissions if needed
chmod +x setup_claude_desktop.py
```

### Debug Mode

Enable debug mode for detailed logging:

```bash
export MCP_DEBUG=true
FRAPPE_SITE=your-site-name ./env/bin/python -m mcp_integration.mcp_http
```

### Log Files

Check these locations for logs:
- **Bench logs**: `logs/` directory in frappe-bench
- **MCP server logs**: Console output when running
- **Claude Desktop logs**: Application-specific log location

## Security Considerations

### Access Control

- **Database Access**: MCP server has full database access through Frappe
- **User Context**: Runs with Administrator privileges by default
- **Network Access**: HTTP server binds to all interfaces (0.0.0.0)

### Recommendations

1. **Restrict Network Access**:
   ```bash
   export MCP_HTTP_HOST=127.0.0.1  # Localhost only
   ```

2. **Use Specific User Context**:
   ```python
   # In custom implementation
   frappe.set_user("specific-user")
   ```

3. **Firewall Configuration**:
   ```bash
   # Block external access to MCP port
   sudo ufw deny from any to any port 3333
   sudo ufw allow from 127.0.0.1 to any port 3333
   ```

4. **Environment Isolation**:
   - Run in development environment only
   - Use separate database for testing
   - Implement proper authentication for production

### Data Privacy

- **Sensitive Data**: Be cautious with sensitive information in queries
- **Logging**: Disable debug mode in production
- **Audit Trail**: Monitor MCP server access and queries

## Advanced Configuration

### Custom Tools

Add custom tools by extending `mcp_shared.py`:

```python
@mcp.tool()
def custom_report(report_name: str) -> dict:
    """Run a custom report."""
    # Implementation here
    pass
```

### Resource Providers

Add custom resources:

```python
@mcp.resource("custom://{resource_type}")
def custom_resource(resource_type: str) -> str:
    """Provide custom resources."""
    # Implementation here
    pass
```

### Error Handling

Customize error handling in route handlers:

```python
try:
    result = frappe.get_doc(doctype, name)
    return {"result": result.as_dict()}
except frappe.DoesNotExistError:
    return {"error": "Document not found"}
except Exception as e:
    return {"error": str(e), "type": type(e).__name__}
```

## Support and Contributing

### Getting Help

1. **Documentation**: This README and inline code comments
2. **Issues**: Check existing issues in the repository
3. **Community**: Frappe community forums and Discord

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Setup

```bash
# Clone and setup development environment
git clone <repository>
cd frappe-bench
bench get-app mcp_integration

# Install in development mode
./env/bin/pip install -e apps/mcp_integration/
```

---

## Quick Start Checklist

- [ ] Frappe bench is set up and working
- [ ] MCP dependencies installed (`pip install mcp fastapi uvicorn`)
- [ ] Environment variables configured (`FRAPPE_SITE=your-site`)
- [ ] HTTP server starts successfully (`bench start` or standalone)
- [ ] Claude Desktop configured (run `python3 setup_claude_desktop.py`)
- [ ] Claude Desktop restarted
- [ ] Test query works in Claude Desktop

**🎉 You're ready to use Frappe with Claude Desktop!**

For questions or issues, refer to the troubleshooting section or create an issue in the repository.
