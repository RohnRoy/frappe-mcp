#!/usr/bin/env python3
"""
Claude Desktop MCP Setup Script for Frappe Integration
Automatically configures Claude Desktop to connect to your Frappe MCP server.
"""

import json
import os
import platform
import shutil
from pathlib import Path


def get_claude_config_path():
    """Get the Claude Desktop configuration file path based on OS."""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        return Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    elif system == "Windows":
        return Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    elif system == "Linux":
        # Try XDG config first, then fallback to .config
        xdg_config = os.environ.get("XDG_CONFIG_HOME")
        if xdg_config:
            return Path(xdg_config) / "Claude" / "claude_desktop_config.json"
        else:
            return Path.home() / ".config" / "Claude" / "claude_desktop_config.json"
    else:
        raise OSError(f"Unsupported operating system: {system}")


def get_current_directory():
    """Get the current working directory (frappe-bench)."""
    return os.getcwd()


def get_python_path():
    """Get the path to the Python executable in the virtual environment."""
    current_dir = get_current_directory()
    python_path = os.path.join(current_dir, "env", "bin", "python")
    
    if not os.path.exists(python_path):
        # Try Windows path
        python_path = os.path.join(current_dir, "env", "Scripts", "python.exe")
    
    if not os.path.exists(python_path):
        raise FileNotFoundError(f"Python executable not found. Expected at: {python_path}")
    
    return python_path


def create_mcp_config():
    """Create the MCP server configuration for Claude Desktop."""
    current_dir = get_current_directory()
    python_path = get_python_path()
    
    config = {
        "mcpServers": {
            "frappe-mcp": {
                "command": python_path,
                "args": [
                    "-m",
                    "mcp_integration.mcp_stdio"
                ],
                "cwd": current_dir,
                "env": {
                    "FRAPPE_SITE": os.environ.get("FRAPPE_SITE", "mcp.local")
                }
            }
        }
    }
    
    return config


def backup_existing_config(config_path):
    """Create a backup of existing configuration."""
    if config_path.exists():
        backup_path = config_path.with_suffix('.json.backup')
        shutil.copy2(config_path, backup_path)
        print(f"✅ Backed up existing config to: {backup_path}")
        return True
    return False


def merge_configs(existing_config, new_config):
    """Merge new MCP server config with existing configuration."""
    if "mcpServers" not in existing_config:
        existing_config["mcpServers"] = {}
    
    # Add or update the frappe-mcp server
    existing_config["mcpServers"]["frappe-mcp"] = new_config["mcpServers"]["frappe-mcp"]
    
    return existing_config


def main():
    """Main setup function."""
    print("🚀 Setting up Claude Desktop integration for Frappe MCP...")
    print()
    
    try:
        # Get configuration paths
        config_path = get_claude_config_path()
        current_dir = get_current_directory()
        python_path = get_python_path()
        
        print(f"📁 Frappe Bench Directory: {current_dir}")
        print(f"🐍 Python Path: {python_path}")
        print(f"⚙️  Claude Config Path: {config_path}")
        print()
        
        # Ensure config directory exists
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create new MCP configuration
        new_config = create_mcp_config()
        
        # Handle existing configuration
        if config_path.exists():
            print("📄 Found existing Claude Desktop configuration")
            backup_existing_config(config_path)
            
            # Load and merge existing config
            with open(config_path, 'r') as f:
                existing_config = json.load(f)
            
            merged_config = merge_configs(existing_config, new_config)
        else:
            print("📄 Creating new Claude Desktop configuration")
            merged_config = new_config
        
        # Write the configuration
        with open(config_path, 'w') as f:
            json.dump(merged_config, f, indent=2)
        
        print(f"✅ Successfully configured Claude Desktop!")
        print()
        print("📋 Configuration Summary:")
        print(f"   • Server Name: frappe-mcp")
        print(f"   • Python Path: {python_path}")
        print(f"   • Working Directory: {current_dir}")
        print(f"   • Frappe Site: {os.environ.get('FRAPPE_SITE', 'mcp.local')}")
        print()
        print("🔄 Next Steps:")
        print("   1. Restart Claude Desktop application")
        print("   2. Open a new conversation")
        print("   3. The Frappe MCP tools should be available automatically")
        print()
        print("🛠️  Available Tools:")
        print("   • get_doc - Fetch documents from Frappe")
        print("   • insert_doc - Create new documents")
        print("   • update_doc - Update existing documents")
        print("   • db_query - Run database queries")
        print()
        print("📚 For more information, see the documentation in README_MCP_SETUP.md")
        
    except Exception as e:
        print(f"❌ Error setting up Claude Desktop integration: {e}")
        print()
        print("🔧 Manual Setup Instructions:")
        print(f"   1. Open: {get_claude_config_path()}")
        print("   2. Add the configuration from claude_desktop_config.json")
        print("   3. Update paths to match your system")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
