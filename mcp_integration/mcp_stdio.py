import os
import sys
import frappe
from .mcp_shared import mcp
from .mcp_config import MCP_CONFIG

def main():
    """Main function to run the MCP STDIO server."""
    site_name = MCP_CONFIG["site"]

    # Get the current working directory
    current_dir = os.getcwd()
    print(f"🔍 Current working directory: {current_dir}", file=sys.stderr)
    print(f"🔍 Site name: {site_name}", file=sys.stderr)

    # Try to find the frappe-bench directory
    frappe_bench_dir = None
    sites_dir = None

    # Method 1: Check if we're already in frappe-bench
    if os.path.exists(os.path.join(current_dir, "sites")):
        frappe_bench_dir = current_dir
        sites_dir = os.path.join(current_dir, "sites")
        print(f"✅ Found frappe-bench at current directory: {frappe_bench_dir}", file=sys.stderr)
    else:
        # Method 2: Try to find frappe-bench from the script location
        script_dir = os.path.dirname(os.path.abspath(__file__))
        print(f"🔍 Script location: {script_dir}", file=sys.stderr)

        # Go up from apps/mcp_integration/mcp_integration/ to frappe-bench
        potential_bench_dir = os.path.dirname(os.path.dirname(os.path.dirname(script_dir)))
        potential_sites_dir = os.path.join(potential_bench_dir, "sites")

        if os.path.exists(potential_sites_dir):
            frappe_bench_dir = potential_bench_dir
            sites_dir = potential_sites_dir
            print(f"✅ Found frappe-bench from script path: {frappe_bench_dir}", file=sys.stderr)
        else:
            # Method 3: Try hardcoded path as fallback
            fallback_bench_dir = "/home/rohn-roy/frappe-bench"
            fallback_sites_dir = os.path.join(fallback_bench_dir, "sites")

            if os.path.exists(fallback_sites_dir):
                frappe_bench_dir = fallback_bench_dir
                sites_dir = fallback_sites_dir
                print(f"✅ Found frappe-bench at fallback location: {frappe_bench_dir}", file=sys.stderr)

    # Final check
    if not frappe_bench_dir or not sites_dir or not os.path.exists(sites_dir):
        print(f"❌ Error: Could not find frappe-bench directory with sites folder", file=sys.stderr)
        print(f"❌ Tried current dir: {current_dir}", file=sys.stderr)
        if 'potential_bench_dir' in locals():
            print(f"❌ Tried script-based path: {potential_bench_dir}", file=sys.stderr)
        print(f"❌ Tried fallback: /home/rohn-roy/frappe-bench", file=sys.stderr)
        print(f"❌ Current directory contents: {os.listdir(current_dir)}", file=sys.stderr)
        sys.exit(1)

    print(f"🔄 Using frappe-bench directory: {frappe_bench_dir}", file=sys.stderr)
    print(f"🔄 Using sites directory: {sites_dir}", file=sys.stderr)

    # Change to frappe-bench directory first, then to sites
    original_cwd = os.getcwd()

    try:
        # Change to frappe-bench directory
        os.chdir(frappe_bench_dir)
        print(f"✅ Changed to frappe-bench directory: {os.getcwd()}", file=sys.stderr)

        # Then change to sites directory so Frappe can find the site
        os.chdir(sites_dir)
        print(f"✅ Changed to sites directory: {os.getcwd()}", file=sys.stderr)

        # Initialize Frappe
        frappe.init(site=site_name)
        frappe.connect()

        print(f"✅ Connected to Frappe site: {site_name}", file=sys.stderr)

        # Change back to frappe-bench directory for MCP server
        os.chdir(frappe_bench_dir)
        print(f"✅ Changed back to frappe-bench for MCP server: {os.getcwd()}", file=sys.stderr)

        # Run the MCP server with STDIO transport
        mcp.run(transport="stdio")

    except Exception as e:
        print(f"❌ Error initializing Frappe: {e}", file=sys.stderr)
        print(f"❌ Site: {site_name}", file=sys.stderr)
        print(f"❌ Current dir: {os.getcwd()}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Cleanup
        try:
            frappe.destroy()
        except:
            pass
        # Ensure we're back in the original directory
        try:
            os.chdir(original_cwd)
        except:
            pass

if __name__ == "__main__":
    main()
