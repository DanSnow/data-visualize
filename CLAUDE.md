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

## Skills

### data-viz-insight
This project includes a custom skill for interactive data visualization and analysis. The skill is automatically triggered when you ask to visualize data, analyze datasets, or create charts.

**When to use:**
- Visualizing CSV, Excel, Parquet, or JSON data files
- Exploring datasets and generating insights
- Creating interactive charts in marimo notebooks
- Analyzing data patterns and trends

**Workflow:**
1. Provide data file path (or the skill will ask for it)
2. Skill auto-explores the data and shows initial findings
3. Skill asks what aspects you're interested in exploring
4. Proposes 3-5 relevant visualizations based on your interests
5. After approval, creates charts in marimo and writes brief conclusions

**Example usage:**
- "Visualize the data in 2025_12_06_transaction_export.csv"
- "Analyze the patterns in my sales data"
- "Create charts showing trends in the dataset"
- "Help me understand the distribution of values in data.xlsx"

**Prerequisites:**
The skill integrates with marimo's MCP server to add visualization cells and retrieve results. Ensure marimo is running with MCP support:
```bash
uv run marimo edit main.py --mcp --no-token
```

The skill uses:
- **Polars** for fast data manipulation
- **Plotly** for interactive visualizations
- **Marimo MCP tools** for notebook integration
