#!/usr/bin/env python3
"""
Fix common bench start issues automatically.
This script helps resolve port conflicts and scheduler issues.
"""

import subprocess
import sys
import os
import signal
import time


def run_command(cmd, capture_output=True):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=capture_output, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def kill_processes_on_ports(ports):
    """Kill processes running on specified ports."""
    print(f"🔍 Checking for processes on ports: {', '.join(map(str, ports))}")
    
    for port in ports:
        success, stdout, stderr = run_command(f"ss -tlnp | grep :{port}")
        if success and stdout.strip():
            print(f"📍 Found process on port {port}")
            # Extract PIDs from ss output
            lines = stdout.strip().split('\n')
            for line in lines:
                if f":{port}" in line and "users:(" in line:
                    # Extract PID from users:(("process",pid=123,fd=4))
                    try:
                        users_part = line.split("users:(")[1]
                        pids = []
                        # Handle multiple processes
                        parts = users_part.split('pid=')
                        for part in parts[1:]:  # Skip first part before first pid=
                            pid_str = part.split(',')[0].split(')')[0]
                            if pid_str.isdigit():
                                pids.append(int(pid_str))
                        
                        for pid in pids:
                            print(f"🔪 Killing process {pid} on port {port}")
                            try:
                                os.kill(pid, signal.SIGTERM)
                                time.sleep(1)
                            except ProcessLookupError:
                                print(f"   Process {pid} already terminated")
                            except PermissionError:
                                print(f"   Permission denied killing {pid}")
                    except Exception as e:
                        print(f"   Error parsing process info: {e}")
        else:
            print(f"✅ Port {port} is free")


def fix_procfile_scheduler():
    """Comment out the scheduler line in Procfile if it's causing issues."""
    procfile_path = "Procfile"
    
    if not os.path.exists(procfile_path):
        print("❌ Procfile not found")
        return False
    
    try:
        with open(procfile_path, 'r') as f:
            lines = f.readlines()
        
        modified = False
        for i, line in enumerate(lines):
            if line.strip().startswith("schedule: bench schedule"):
                lines[i] = "# schedule: bench schedule  # Disabled for development - can cause startup issues\n"
                modified = True
                print("🔧 Disabled scheduler in Procfile")
                break
        
        if modified:
            with open(procfile_path, 'w') as f:
                f.writelines(lines)
            return True
        else:
            print("✅ Scheduler already disabled in Procfile")
            return True
            
    except Exception as e:
        print(f"❌ Error modifying Procfile: {e}")
        return False


def check_redis_processes():
    """Check for and clean up Redis processes."""
    print("🔍 Checking Redis processes...")
    
    success, stdout, stderr = run_command("ps aux | grep redis-server")
    if success and stdout:
        redis_processes = []
        for line in stdout.split('\n'):
            if 'redis-server' in line and not 'grep' in line:
                parts = line.split()
                if len(parts) > 1:
                    try:
                        pid = int(parts[1])
                        redis_processes.append((pid, line))
                    except ValueError:
                        continue
        
        if redis_processes:
            print(f"📋 Found {len(redis_processes)} Redis processes:")
            for pid, line in redis_processes:
                print(f"   PID {pid}: {' '.join(line.split()[10:])}")
            
            # Ask user if they want to kill Redis processes
            response = input("\n🤔 Kill Redis processes to avoid conflicts? (y/N): ").lower()
            if response == 'y':
                for pid, _ in redis_processes:
                    try:
                        os.kill(pid, signal.SIGTERM)
                        print(f"🔪 Killed Redis process {pid}")
                    except ProcessLookupError:
                        print(f"   Process {pid} already terminated")
                    except PermissionError:
                        print(f"   Permission denied killing {pid}")
                time.sleep(2)
        else:
            print("✅ No Redis processes found")


def main():
    """Main function to fix bench start issues."""
    print("🔧 Frappe Bench Start Fixer")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("sites"):
        print("❌ Error: Not in frappe-bench directory")
        print("Please run this script from your frappe-bench directory")
        sys.exit(1)
    
    print(f"📁 Working in: {os.getcwd()}")
    print()
    
    # Step 1: Fix Procfile scheduler
    print("🔧 Step 1: Fixing Procfile scheduler...")
    fix_procfile_scheduler()
    print()
    
    # Step 2: Check Redis processes
    check_redis_processes()
    print()
    
    # Step 3: Kill processes on common ports
    print("🔧 Step 3: Checking port conflicts...")
    common_ports = [3333, 8004, 11004, 13004, 9004]
    kill_processes_on_ports(common_ports)
    print()
    
    # Step 4: Test MCP server if it's running
    print("🧪 Step 4: Testing MCP server...")
    success, stdout, stderr = run_command("curl -s http://localhost:3333/ping")
    if success and "ok" in stdout:
        print("✅ MCP server is responding")
    else:
        print("ℹ️  MCP server not running (this is normal if bench isn't started)")
    print()
    
    print("🎉 Fixes applied! Try running 'bench start' now.")
    print()
    print("💡 Tips:")
    print("   • If bench start still fails, check the logs for specific errors")
    print("   • The scheduler is disabled for development - this is normal")
    print("   • Run 'python3 test_mcp_connection.py' to test MCP integration")
    print("   • For production, you may want to re-enable the scheduler")


if __name__ == "__main__":
    main()
