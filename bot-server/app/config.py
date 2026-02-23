import os
import re

SCHEMA_SERVICE_URL = os.getenv("SCHEMA_SERVICE_URL", "http://127.0.0.1:8001")
VALUES_SERVICE_URL = os.getenv("VALUES_SERVICE_URL", "http://127.0.0.1:8000")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b-instruct")

OLLAMA_OPTIONS = {
    "temperature": 0.0,
    "top_p": 0.9,
    "num_ctx": 4096,
}

KNOWN_APPS = ["chat", "matchmaking", "tournament"]

ENV_SET_RE = re.compile(
    r"set\s+(?P<key>[A-Za-z0-9_]+)\s+env\s+to\s+(?P<val>[^\s]+)\s+for\s+(?P<app>chat|matchmaking|tournament)\s+service",
    re.IGNORECASE,
)

MEM_SET_RE = re.compile(
    r"set\s+(?P<app>chat|matchmaking|tournament)\s+service\s+memory\s+to\s+(?P<num>\d+)\s*(?P<unit>mb|gb)\b",
    re.IGNORECASE,
)

CPU_SET_RE = re.compile(
    r"lower\s+cpu\s+limit\s+of\s+(?P<app>chat|matchmaking|tournament)\s+service\s+to\s+%?(?P<pct>\d{1,3})%?",
    re.IGNORECASE,
)