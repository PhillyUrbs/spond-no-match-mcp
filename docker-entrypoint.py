"""Adapt the deployment token to the upstream per-caller file format."""

import os
import sys
import tempfile
from pathlib import Path


if not os.environ.get("MCP_CALLERS_DIR"):
    token = os.environ.get("MCP_AUTH_TOKEN", "").strip()
    if len(token.encode()) < 16:
        raise SystemExit("MCP_AUTH_TOKEN must be at least 16 bytes, or set MCP_CALLERS_DIR")
    callers = Path(tempfile.mkdtemp(prefix="spond-callers-"))
    (callers / "read").mkdir(mode=0o700)
    token_file = callers / "read" / "compose"
    fd = os.open(token_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        file.write(token)
    os.environ["MCP_CALLERS_DIR"] = str(callers)

os.execv(sys.executable, [sys.executable, "/app/main.py"])
