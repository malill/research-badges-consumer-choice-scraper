#!/usr/bin/env python3
"""
Cross-platform runner script for AmazeScrape.
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path


def run_spider():
    """Run the Amazon spider."""
    # Get the project root directory
    project_root = Path(__file__).parent
    amazescrape_dir = project_root / "amazescrape"
    
    # Change to the amazescrape directory
    os.chdir(amazescrape_dir)
    
    # Run scrapy crawl amazon using uv
    try:
        subprocess.run(["uv", "run", "scrapy", "crawl", "amazon"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running spider: {e}")
        sys.exit(1)


def get_platform_info():
    """Get platform-specific information."""
    system = platform.system().lower()
    machine = platform.machine().lower()
    
    is_raspberry_pi = (
        system == "linux" and 
        (machine.startswith("arm") or machine.startswith("aarch64")) and
        Path("/proc/device-tree/model").exists()
    )
    
    return {
        "system": system,
        "machine": machine,
        "is_raspberry_pi": is_raspberry_pi,
        "is_windows": system == "windows",
        "is_macos": system == "darwin",
        "is_linux": system == "linux"
    }


def check_uv_installation():
    """Check if uv is installed and provide platform-specific installation instructions."""
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
        print("✓ uv is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        platform_info = get_platform_info()
        print("✗ uv is not installed. Please install uv first:")
        
        if platform_info["is_windows"]:
            print("  PowerShell: powershell -c \"irm https://astral.sh/uv/install.ps1 | iex\"")
            print("  Or with pip: pip install uv")
        else:
            print("  curl -LsSf https://astral.sh/uv/install.sh | sh")
            print("  Or with pip: pip install uv")
        return False


def install_service():
    """Install the scraper as a system service."""
    platform_info = get_platform_info()
    project_root = Path(__file__).parent.absolute()
    
    if platform_info["is_linux"]:
        # Install systemd service
        service_file = project_root / "amazescrape.service"
        if not service_file.exists():
            print("✗ Service file not found. Please ensure amazescrape.service exists.")
            return False
            
        try:
            # Update service file with current project path
            service_content = service_file.read_text()
            service_content = service_content.replace("/home/pi/amazescrape", str(project_root))
            
            # Write to systemd directory
            subprocess.run([
                "sudo", "cp", str(service_file), "/etc/systemd/system/"
            ], check=True)
            
            subprocess.run(["sudo", "systemctl", "daemon-reload"], check=True)
            subprocess.run(["sudo", "systemctl", "enable", "amazescrape.service"], check=True)
            
            print("✓ Service installed successfully")
            print("  Start: sudo systemctl start amazescrape.service")
            print("  Stop:  sudo systemctl stop amazescrape.service")
            print("  Logs:  sudo journalctl -f -u amazescrape.service")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Error installing service: {e}")
            return False
    else:
        print(f"✗ Service installation not supported on {platform_info['system']}")
        print("  Use manual startup or platform-specific service managers")
        return False


def dev_setup():
    """Set up development environment."""
    platform_info = get_platform_info()
    print(f"Setting up AmazeScrape development environment on {platform_info['system']}...")
    
    # Get the project root directory
    project_root = Path(__file__).parent
    
    # Change to the project root directory
    os.chdir(project_root)
    
    # Check if uv is available
    if not check_uv_installation():
        sys.exit(1)
    
    # Sync dependencies with dev extras
    try:
        print("Installing dependencies...")
        subprocess.run(["uv", "sync", "--extra", "dev"], check=True)
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing dependencies: {e}")
        sys.exit(1)
    
    print("\nDevelopment environment ready!")
    print("Available commands:")
    print("  uv run python run.py run      - Run the scraper")
    if platform_info["is_linux"]:
        print("  uv run python run.py service  - Install as system service")


if __name__ == "__main__":
    platform_info = get_platform_info()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "run":
            run_spider()
        elif command == "dev":
            dev_setup()
        elif command == "service":
            if platform_info["is_linux"]:
                install_service()
            else:
                print(f"Service installation not supported on {platform_info['system']}")
                sys.exit(1)
        else:
            print("Available commands: run, dev" + (", service" if platform_info["is_linux"] else ""))
            sys.exit(1)
    else:
        print("AmazeScrape Runner")
        print(f"Platform: {platform_info['system']} ({platform_info['machine']})")
        if platform_info["is_raspberry_pi"]:
            print("Detected: Raspberry Pi")
        print("\nAvailable commands:")
        print("  python run.py run  - Run the Amazon spider")
        print("  python run.py dev  - Set up development environment")
        if platform_info["is_linux"]:
            print("  python run.py service - Install as system service")
        print("\nOr use with uv:")
        print("  uv run python run.py run")
        print("  uv run python run.py dev")
        if platform_info["is_linux"]:
            print("  uv run python run.py service")