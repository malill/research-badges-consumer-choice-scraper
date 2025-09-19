# AmazeScrape - A Python Web Scraper :snake:

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Scrapy](https://img.shields.io/badge/scrapy-2.11.0-blue.svg)](https://scrapy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Description :page_facing_up:

A web scraper that is simply amazing...

### Proxy Rotation :arrows_counterclockwise:

Currently, there is no proxy rotation implemented. However, it is planned to be implemented in the future.

### Random User Agent :bust_in_silhouette:

This project uses a random user agent to avoid being banned by the websites that we're scraping. The user agents are stored in a list in the `settings.py` file.

The current user agents are:

```python
# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT_LIST = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.60 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.88 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:88.0) Gecko/20100101 Chrome/100.0",
]
```

### Random Call Interval :alarm_clock:

This project uses a random call interval to avoid being banned by the websites that we're scraping.

### Database :floppy_disk:

Scraped information are stored in a database. Currently, the database used is SQLite.

## Installation :computer:

### Prerequisites

This project uses `uv` for fast Python package management and supports **Python 3.11+**.

### Project Setup

**Cross-platform setup:**

1. Clone the repository:
```sh
# Choose your preferred location
# Windows: cd C:\Projects
# macOS/Linux: cd ~/Projects
# Raspberry Pi: cd /home/pi

git clone https://github.com/malill/amazescrape.git
cd amazescrape
```

2. Quick setup (detects your platform automatically):
```sh
uv run python run.py dev
```

### Install Dependencies

For runtime dependencies only:
```sh
uv sync
```

For development (includes linting, testing, documentation tools):
```sh
uv sync --extra dev
```

### Quick Setup

For a complete development environment setup:
```sh
uv run python run.py dev
```

## Run the Scraper :rocket:

### Quick Start

Run the scraper directly:
```sh
uv run python run.py run
```

Or run scrapy directly:
```sh
cd amazescrape && uv run scrapy crawl amazon
```

### Production Deployment (Raspberry Pi Only)

For production deployment on Raspberry Pi, you can install the scraper as a systemd service:

**Automatic Installation:**
```sh
# Automatically install and configure systemd service
uv run python run.py service

# Service management
sudo systemctl start amazescrape.service
sudo systemctl stop amazescrape.service
sudo systemctl status amazescrape.service

# View logs
sudo journalctl -f -u amazescrape.service
```

**Manual Installation:**
If you prefer manual setup, the `amazescrape.service` file is included in the project and can be customized for your specific deployment path.

## Development :wrench:

### Cross-Platform Commands

The runner script automatically detects your platform and provides appropriate commands:

```sh
# Development setup (detects platform automatically)
uv run python run.py dev   # Set up complete development environment

# Running the scraper
uv run python run.py run   # Run the Amazon spider

# Service management (Raspberry Pi deployment only)
uv run python run.py service  # Install as system service on Raspberry Pi

# Direct uv commands (work on all platforms)
uv sync                    # Install runtime dependencies only
uv sync --extra dev        # Install all dependencies including dev tools

# Development tools
uv run pytest             # Run tests
uv run black amazescrape/  # Format code with black
uv run isort amazescrape/  # Sort imports with isort
uv run ruff check .        # Lint code with ruff
uv run ruff format .       # Format code with ruff
uv run mypy amazescrape/   # Type checking with mypy

# Package management
uv add package-name                    # Add runtime dependency
uv add --dev package-name              # Add development dependency
uv add --optional dev package-name     # Add to dev optional dependencies
uv remove package-name                 # Remove dependency

# Building
uv build                   # Build the package
```

### Platform-Specific Notes

**Local Development (Windows, macOS, Raspberry Pi):**
- Full `uv` and Python development environment supported
- Cross-platform path handling automatically adjusted
- Same commands work on all platforms for development

**Production Deployment (Raspberry Pi only):**
- Automatic Raspberry Pi hardware detection
- Systemd service installation and management
- Optimized for ARM architecture

## Contributing :family:

## License :memo:

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details
