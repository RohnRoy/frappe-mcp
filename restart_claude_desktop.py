#!/usr/bin/env python3
"""
Script to restart Claude Desktop and verify MCP integration.
"""

import subprocess
import sys
import time
import os


def run_command(cmd, capture_output=True):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=capture_output, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def kill_claude_desktop():
    """Kill any running Claude Desktop processes."""
    print("🔍 Looking for Claude Desktop processes...")
    
    success, stdout, stderr = run_command("ps aux | grep -i claude")
    if success and stdout:
        claude_processes = []
        for line in stdout.split('\n'):
            if 'claude' in line.lower() and not 'grep' in line and not 'python' in line:
                parts = line.split()
                if len(parts) > 1:
                    try:
                        pid = int(parts[1])
                        claude_processes.append((pid, ' '.join(parts[10:])))
                    except ValueError:
                        continue
        
        if claude_processes:
            print(f"📋 Found {len(claude_processes)} Claude Desktop processes:")
            for pid, cmd in claude_processes:
                print(f"   PID {pid}: {cmd}")
            
            print("🔪 Killing Claude Desktop processes...")
            for pid, _ in claude_processes:
                try:
                    run_command(f"kill {pid}")
                    print(f"   Killed process {pid}")
                except Exception as e:
                    print(f"   Error killing {pid}: {e}")
            
            time.sleep(2)
            print("✅ Claude Desktop processes terminated")
        else:
            print("✅ No Claude Desktop processes found")
    else:
        print("✅ No Claude Desktop processes found")


def start_claude_desktop():
    """Start Claude Desktop."""
    print("🚀 Starting Claude Desktop...")
    
    # Try different ways to start Claude Desktop
    claude_commands = [
        "claude-desktop",
        "/usr/bin/claude-desktop", 
        "/opt/Claude/claude-desktop",
        "flatpak run com.anthropic.Claude"
    ]
    
    for cmd in claude_commands:
        print(f"   Trying: {cmd}")
        success, stdout, stderr = run_command(f"which {cmd.split()[0]}")
        if success or cmd.startswith("flatpak"):
            print(f"✅ Starting Claude Desktop with: {cmd}")
            # Start in background
            subprocess.Popen(cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    
    print("❌ Could not find Claude Desktop executable")
    print("💡 Please start Claude Desktop manually")
    return False


def test_mcp_integration():
    """Test the MCP integration."""
    print("🧪 Testing MCP integration...")
    
    success, stdout, stderr = run_command("python3 test_mcp_connection.py")
    if success:
        print("✅ MCP integration test passed")
        return True
    else:
        print("❌ MCP integration test failed")
        print(f"Error: {stderr}")
        return False


def main():
    """Main function."""
    print("🔄 Claude Desktop Restart & MCP Test")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("sites"):
        print("❌ Error: Not in frappe-bench directory")
        print("Please run this script from your frappe-bench directory")
        sys.exit(1)
    
    print(f"📁 Working in: {os.getcwd()}")
    print()
    
    # Step 1: Kill existing Claude Desktop
    kill_claude_desktop()
    print()
    
    # Step 2: Test MCP integration
    if not test_mcp_integration():
        print("❌ MCP integration test failed. Please fix issues before restarting Claude Desktop.")
        sys.exit(1)
    print()
    
    # Step 3: Start Claude Desktop
    if start_claude_desktop():
        print("✅ Claude Desktop started successfully")
        print()
        print("🎯 Next Steps:")
        print("1. Wait a few seconds for Claude Desktop to fully load")
        print("2. Open a new conversation in Claude Desktop")
        print("3. Test with: 'Show me the Administrator user details'")
        print("4. Or try: 'List all users in the system'")
        print()
        print("💡 If it doesn't work:")
        print("   • Check Claude Desktop logs: ~/.config/Claude/logs/")
        print("   • Run: tail -f ~/.config/Claude/logs/mcp-server-frappe-mcp.log")
        print("   • Look for connection errors or startup issues")
    else:
        print("❌ Could not start Claude Desktop automatically")
        print()
        print("🔧 Manual Steps:")
        print("1. Start Claude Desktop manually")
        print("2. Open a new conversation")
        print("3. Test with: 'Show me the Administrator user details'")
    
    print()
    print("🎉 Setup complete! Your Frappe MCP integration should now work with Claude Desktop.")


if __name__ == "__main__":
    main()
