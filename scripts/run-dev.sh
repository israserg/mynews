#!/usr/bin/env bash
# Run mynews from this checkout (development). The deployer MCP uses its own runtime folder.
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec "$root/.venv/bin/python" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --app-dir "$root"
