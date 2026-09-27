#!/bin/bash
# Quick setup script for NUPACK MCP
# Comprehensive nucleic acid analysis toolkit for thermodynamic analysis and structure prediction

set -e
cd "$(dirname "$0")"

echo "Setting up NUPACK MCP..."

# Create conda/mamba environment with Python 3.10
(command -v mamba >/dev/null 2>&1 && mamba create -p ./env python=3.10 -y) || \
(command -v conda >/dev/null 2>&1 && conda create -p ./env python=3.10 -y) || \
(echo "Warning: Neither mamba nor conda found, creating venv instead" && python3 -m venv ./env)

# Install scientific dependencies via conda (preferred) or pip
(command -v mamba >/dev/null 2>&1 && mamba install -p ./env -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y) || \
(command -v conda >/dev/null 2>&1 && conda install -p ./env -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y) || \
./env/bin/pip install numpy scipy pandas matplotlib seaborn jinja2

# Install MCP dependencies
./env/bin/pip install fastmcp loguru --ignore-installed

echo "Setup complete for NUPACK MCP!"
echo "To activate: conda activate ./env"
