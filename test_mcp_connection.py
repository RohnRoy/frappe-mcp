#!/usr/bin/env python3
"""
Test script to verify MCP server connection and functionality.
Run this to test both HTTP and STDIO servers before using with Claude Desktop.
"""

import json
import subprocess
import sys
import time
import os
from pathlib import Path


def test_http_server():
    """Test the HTTP MCP server."""
    print("🧪 Testing HTTP MCP Server...")
    
    try:
        import requests
    except ImportError:
        print("⚠️  requests not installed, skipping HTTP tests")
        return False
    
    try:
        # Test basic endpoints
        response = requests.get("http://localhost:3333/ping", timeout=5)
        if response.status_code == 200:
            print("✅ HTTP server is responding")
            
            # Test Frappe status
            response = requests.get("http://localhost:3333/frappe/status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "ok":
                    print("✅ Frappe connection is working")
                    return True
                else:
                    print(f"❌ Frappe status error: {data}")
            else:
                print(f"❌ Frappe status check failed: {response.status_code}")
        else:
            print(f"❌ HTTP server not responding: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ HTTP server not running or not accessible")
    except Exception as e:
        print(f"❌ HTTP test error: {e}")
    
    return False


def test_stdio_server():
    """Test the STDIO MCP server."""
    print("🧪 Testing STDIO MCP Server...")
    
    try:
        # Start the STDIO server
        env = os.environ.copy()
        env["FRAPPE_SITE"] = "mcp.local"
        
        process = subprocess.Popen(
            ["./env/bin/python", "-m", "mcp_integration.mcp_stdio"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env
        )
        
        # Wait a moment for startup
        time.sleep(2)
        
        # Send initialization message
        init_message = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"}
            }
        }
        
        process.stdin.write(json.dumps(init_message) + "\n")
        process.stdin.flush()
        
        # Read response
        response_line = process.stdout.readline()
        if response_line:
            try:
                response = json.loads(response_line.strip())
                if response.get("result", {}).get("serverInfo", {}).get("name"):
                    print("✅ STDIO server initialized successfully")
                    
                    # Send initialized notification
                    init_notification = {
                        "jsonrpc": "2.0",
                        "method": "notifications/initialized",
                        "params": {}
                    }
                    process.stdin.write(json.dumps(init_notification) + "\n")
                    process.stdin.flush()
                    
                    # Test tools list
                    tools_message = {
                        "jsonrpc": "2.0",
                        "id": 2,
                        "method": "tools/list",
                        "params": {}
                    }
                    process.stdin.write(json.dumps(tools_message) + "\n")
                    process.stdin.flush()
                    
                    # Read tools response
                    tools_response_line = process.stdout.readline()
                    if tools_response_line:
                        tools_response = json.loads(tools_response_line.strip())
                        tools = tools_response.get("result", {}).get("tools", [])
                        if tools:
                            print(f"✅ Found {len(tools)} tools: {[t['name'] for t in tools]}")
                            process.terminate()
                            return True
                        else:
                            print("❌ No tools found in response")
                    else:
                        print("❌ No tools response received")
                else:
                    print(f"❌ Invalid initialization response: {response}")
            except json.JSONDecodeError as e:
                print(f"❌ Invalid JSON response: {e}")
                print(f"Raw response: {response_line}")
        else:
            print("❌ No response from STDIO server")
        
        # Check for errors
        process.terminate()
        stderr_output = process.stderr.read()
        if stderr_output:
            print(f"📋 Server stderr: {stderr_output}")
        
    except Exception as e:
        print(f"❌ STDIO test error: {e}")
    
    return False


def check_claude_config():
    """Check Claude Desktop configuration."""
    print("🧪 Checking Claude Desktop Configuration...")
    
    # Find Claude config file
    config_paths = [
        Path.home() / ".config" / "Claude" / "claude_desktop_config.json",
        Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
        Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    ]
    
    config_path = None
    for path in config_paths:
        if path.exists():
            config_path = path
            break
    
    if not config_path:
        print("❌ Claude Desktop config file not found")
        print("Expected locations:")
        for path in config_paths:
            print(f"   • {path}")
        return False
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        frappe_server = config.get("mcpServers", {}).get("frappe-mcp")
        if not frappe_server:
            print("❌ frappe-mcp server not found in configuration")
            return False
        
        print(f"✅ Found Claude config at: {config_path}")
        print(f"✅ Server command: {frappe_server.get('command')}")
        print(f"✅ Working directory: {frappe_server.get('cwd')}")
        print(f"✅ Site: {frappe_server.get('env', {}).get('FRAPPE_SITE')}")
        
        # Verify paths exist
        command_path = Path(frappe_server.get('command', ''))
        if not command_path.exists():
            print(f"❌ Python executable not found: {command_path}")
            return False
        
        cwd_path = Path(frappe_server.get('cwd', ''))
        if not cwd_path.exists():
            print(f"❌ Working directory not found: {cwd_path}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading Claude config: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 MCP Connection Test Suite")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("sites").exists():
        print("❌ Error: Not in frappe-bench directory")
        print("Please run this script from your frappe-bench directory")
        sys.exit(1)
    
    print(f"📁 Running from: {os.getcwd()}")
    print()
    
    # Test results
    results = {
        "claude_config": check_claude_config(),
        "stdio_server": test_stdio_server(),
        "http_server": test_http_server()
    }
    
    print()
    print("📊 Test Results Summary:")
    print("=" * 30)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print()
    
    if all(results.values()):
        print("🎉 All tests passed! Your MCP integration is ready to use.")
        print()
        print("Next steps:")
        print("1. Restart Claude Desktop")
        print("2. Open a new conversation")
        print("3. Ask: 'Show me the Administrator user details'")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print()
        print("Common fixes:")
        print("1. Make sure you're in the frappe-bench directory")
        print("2. Start the HTTP server: bench start")
        print("3. Check Claude Desktop configuration")
        print("4. Restart Claude Desktop after config changes")
    
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
