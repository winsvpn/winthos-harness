#!/bin/bash
# run_python.sh — run a pptx skill Python script (or python -c code) with the
# interpreter that fits the current runtime.
#
# Usage:
#   bash run_python.sh <script.py> [args...]
#   bash run_python.sh -c "<python code>"
#
# Cloud sandbox (IS_SANDBOX=1 or CLOUD_SANDBOX=1): the image's python3 already
# ships python-pptx, Pillow and lxml, so run it directly. `uv run --with` does
# not reuse those packages there and would download and install them into a new
# throwaway environment on every call. If the image Python cannot import them,
# warn and fall back to uv so the task still runs.
#
# Desktop: run through `uv run --with python-pptx` (python-pptx brings Pillow
# and lxml), an isolated cached environment that leaves the user's Python alone.
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: bash run_python.sh <script.py> [args...]" >&2
  echo "       bash run_python.sh -c \"<python code>\"" >&2
  exit 2
fi

is_cloud_sandbox() { [ "${IS_SANDBOX:-}" = "1" ] || [ "${CLOUD_SANDBOX:-}" = "1" ]; }

if is_cloud_sandbox; then
  # find_spec locates the packages without importing them, so the check stays cheap.
  if command -v python3 >/dev/null 2>&1 && python3 -c '
import importlib.util, sys
sys.exit(0 if all(importlib.util.find_spec(m) for m in ("pptx", "PIL", "lxml")) else 1)
' 2>/dev/null; then
    exec python3 "$@"
  fi
  echo "Cloud sandbox: python3 cannot import the preinstalled python-pptx / Pillow / lxml;" \
    "falling back to uv run --with python-pptx. Report the missing image packages." >&2
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "Error: uv not found." >&2
  if is_cloud_sandbox; then
    echo "Cloud sandbox: uv should be preinstalled in the image -- report the missing dependency." >&2
  else
    echo "Install uv (brew install uv, or the official uv installer), then retry." >&2
  fi
  exit 127
fi

exec uv run --with python-pptx python "$@"
