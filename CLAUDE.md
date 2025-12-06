# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based data visualization project built with:
- **marimo**: A reactive Python notebook framework that runs as both notebooks and scripts
- **Polars**: Modern DataFrame library for data manipulation (used instead of pandas)
- **Plotly**: Interactive visualization library
- **Python 3.12+**: Minimum required version

The project uses **uv** for dependency management and virtual environment handling.

## Development Commands

### Environment Setup
```bash
# Install dependencies (creates .venv automatically)
uv sync

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows
```

### Running the Application
```bash
# Run marimo notebook interactively (opens browser on http://localhost:2718)
marimo edit main.py

# Run as a script (non-interactive)
marimo run main.py

# Run as an app server
python main.py
```

### Dependency Management
```bash
# Add new dependency
uv add <package-name>

# Add development dependency
uv add --dev <package-name>

# Update dependencies
uv sync
```

## Architecture

### Marimo Notebooks
- **main.py**: The primary marimo application entry point
- Marimo apps are structured as reactive notebooks where cells are Python functions decorated with `@app.cell`
- Each cell returns variables that become available to dependent cells
- When a cell's inputs change, it automatically re-executes (reactive execution)
- Notebooks can be run interactively (`marimo edit`) or as web apps (`marimo run`)

### MCP Server Integration
- The project includes MCP (Model Context Protocol) server configuration in `.mcp.json`
- Marimo provides an MCP server at `http://localhost:2718/mcp/server` when running
- This enables external tools and AI assistants to interact with the running marimo instance

### Data Flow Pattern
When working with this codebase:
1. Use **Polars** (not pandas) for data manipulation - it's faster and has a more consistent API
2. Use **Plotly** for creating interactive visualizations
3. Structure code in marimo cells following reactive programming principles:
   - Each cell should be a pure function when possible
   - Return variables that other cells need
   - Avoid side effects that break reactivity

### Key Dependencies
- `marimo[recommended,mcp]`: Includes recommended extras for enhanced functionality and MCP support
- `plotly>=6.5.0`: For interactive charts
- `polars>=1.35.2`: For efficient data manipulation
