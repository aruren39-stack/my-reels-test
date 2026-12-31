"""Claude WebFetch initial URL check. Prefer fetch.py for redirect checks."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline"))
from site_policy import allowed

try:
    url = (json.load(sys.stdin).get("tool_input") or {}).get("url", "")
    if not allowed(url):
        raise ValueError("URL is outside the allowlist")
except (ValueError, TypeError, OSError):
    print("許可サイト一覧にない HTTPS URL のため停止しました。", file=sys.stderr)
    sys.exit(2)
