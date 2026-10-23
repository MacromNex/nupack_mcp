#!/bin/bash
# Quick setup script for NUPACK MCP
# Comprehensive nucleic acid analysis toolkit for thermodynamic analysis and structure prediction

set -e
cd "$(dirname "$0")"

echo "Setting up NUPACK MCP..."

# --- NUPACK 4 source archive -------------------------------------------------
# NUPACK 4 is not on PyPI. Register (free, non-commercial academic licence) at
# https://www.nupack.org/downloads, download the NUPACK 4 archive, and place it
# in this directory as nupack-4*.zip (or point NUPACK_ZIP at it).
NUPACK_ZIP="${NUPACK_ZIP:-}"
if [ -z "$NUPACK_ZIP" ]; then
    NUPACK_ZIP="$(ls -1 nupack-4*.zip NUPACK-4*.zip 2>/dev/null | head -n 1 || true)"
fi
[ -f "$NUPACK_ZIP" ] || NUPACK_ZIP=""

# A prebuilt wheel may also be supplied directly (e.g. a Linux cp310 wheel).
NUPACK_WHEEL="${NUPACK_WHEEL:-}"
if [ -z "$NUPACK_WHEEL" ]; then
    NUPACK_WHEEL="$(ls -1 nupack-4*.whl 2>/dev/null | head -n 1 || true)"
fi
[ -f "$NUPACK_WHEEL" ] || NUPACK_WHEEL=""

# Use whichever python3 is available for stdlib-only zip inspection.
SYS_PY="$(command -v python3 || command -v python)"

# Pick the interpreter version the archive ships a wheel for, defaulting to 3.11.
PY_VERSION="${PY_VERSION:-3.10}"
if [ -n "$NUPACK_WHEEL" ]; then
    WHEEL_CP="$(basename "$NUPACK_WHEEL" | grep -o 'cp3[0-9][0-9]' | head -n 1 || true)"
    [ -n "$WHEEL_CP" ] && PY_VERSION="${WHEEL_CP#cp}" && PY_VERSION="${PY_VERSION:0:1}.${PY_VERSION:1}"
    echo "Found NUPACK wheel: $NUPACK_WHEEL (using Python $PY_VERSION)"
elif [ -n "$NUPACK_ZIP" ]; then
    WHEEL_CP="$("$SYS_PY" - "$NUPACK_ZIP" <<'PYEOF' 2>/dev/null || true
import re, sys, zipfile
try:
    names = zipfile.ZipFile(sys.argv[1]).namelist()
except Exception:
    sys.exit(0)
for n in names:
    m = re.search(r'cp3(\d\d)', n)
    if m:
        print("3." + m.group(1)); break
PYEOF
)"
    [ -n "$WHEEL_CP" ] && PY_VERSION="$WHEEL_CP"
    echo "Found NUPACK archive: $NUPACK_ZIP (using Python $PY_VERSION)"
else
    echo "Note: no NUPACK 4 archive found; expecting Python $PY_VERSION."
fi

# Create conda/mamba environment with the matching Python
(command -v mamba >/dev/null 2>&1 && mamba create -p ./env "python=$PY_VERSION" -y) || \
(command -v conda >/dev/null 2>&1 && conda create -p ./env "python=$PY_VERSION" -y) || \
(echo "Warning: Neither mamba nor conda found, creating venv instead" && python3 -m venv ./env)

# Install scientific dependencies via conda (preferred) or pip
(command -v mamba >/dev/null 2>&1 && mamba install -p ./env -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y) || \
(command -v conda >/dev/null 2>&1 && conda install -p ./env -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y) || \
./env/bin/pip install numpy scipy pandas matplotlib seaborn jinja2

# Install MCP dependencies
./env/bin/pip install fastmcp loguru

# --- Install NUPACK 4 itself -------------------------------------------------
if [ -n "$NUPACK_WHEEL" ]; then
    echo "Installing NUPACK from $NUPACK_WHEEL"
    ./env/bin/pip install "$NUPACK_WHEEL"
    ./env/bin/python -c "import nupack; print('NUPACK', getattr(nupack, '__version__', 'installed'))"
elif [ -n "$NUPACK_ZIP" ]; then
    EXTRACT_DIR="${NUPACK_EXTRACT_DIR:-repo/nupack}"
    echo "Extracting $NUPACK_ZIP -> $EXTRACT_DIR"
    mkdir -p "$EXTRACT_DIR"
    ./env/bin/python -m zipfile -e "$NUPACK_ZIP" "$EXTRACT_DIR"

    # The archive ships a package/ directory holding the wheels and sdist.
    PKG_DIR="$(dirname "$(find "$EXTRACT_DIR" -maxdepth 4 -name 'setup.py' -path '*package*' 2>/dev/null | head -n 1)")"
    if [ -z "$PKG_DIR" ] || [ ! -d "$PKG_DIR" ]; then
        PKG_DIR="$(dirname "$(find "$EXTRACT_DIR" -maxdepth 4 -name 'nupack-*.whl' 2>/dev/null | head -n 1)")"
    fi
    if [ -z "$PKG_DIR" ] || [ ! -d "$PKG_DIR" ]; then
        PKG_DIR="$EXTRACT_DIR"
    fi

    echo "Installing NUPACK from $PKG_DIR"
    ./env/bin/pip install nupack -f "$PKG_DIR"
    ./env/bin/python -c "import nupack; print('NUPACK', getattr(nupack, '__version__', 'installed'))"
else
    echo
    echo "======================================================================"
    echo "NUPACK 4 was NOT installed."
    echo "  1. Register (free, non-commercial academic licence):"
    echo "     https://www.nupack.org/downloads"
    echo "  2. Download the NUPACK 4 archive for Linux."
    echo "  3. Place it next to this script as nupack-4*.zip"
    echo "     (or a prebuilt wheel as nupack-4*.whl),"
    echo "  4. Re-run:  bash quick_setup.sh"
    echo "Until then the scripts run their built-in approximations, which are"
    echo "NOT NUPACK results."
    echo "======================================================================"
fi

echo "Setup complete for NUPACK MCP!"
echo "To activate: conda activate ./env"
