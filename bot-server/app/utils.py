import json
from typing import Any, Dict, Optional
from fastapi import HTTPException

def deep_merge(base: Any, patch: Any) -> Any:
    if isinstance(base, dict) and isinstance(patch, dict):
        out = dict(base)
        for k, v in patch.items():
            out[k] = deep_merge(out.get(k), v)
        return out
    return patch

def extract_first_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)
    start = text.find("{")
    if start == -1: raise ValueError("No JSON found")
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{": depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0: return json.loads(text[start:i+1])
    raise ValueError("Invalid JSON")

def reject_unknown_top_level_patch_keys(schema: Dict[str, Any], patch: Dict[str, Any]) -> None:
    if schema.get("type") != "object": return
    allowed = set(schema.get("properties", {}).keys())
    unknown = [k for k in patch.keys() if k not in allowed]
    if unknown:
        raise HTTPException(500, f"Unknown keys in patch: {unknown}")