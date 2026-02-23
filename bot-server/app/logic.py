import json
import re
from typing import Dict, Any, Optional

from fastapi import HTTPException
from jsonschema import Draft202012Validator

from .config import KNOWN_APPS, ENV_SET_RE, MEM_SET_RE, CPU_SET_RE
from .errors import raise_user_friendly
from .ollama import ollama_generate
from .schema_client import fetch_schema_and_values
from .utils import extract_first_json, deep_merge, reject_unknown_top_level_patch_keys

def _to_mib(num: int, unit: str) -> int:
    return num * 1024 if (unit or "").lower() == "gb" else num

def _find_container_location(values: Dict[str, Any], app_name: str):
    workloads = values.get("workloads") or {}
    for kind in ["deployments", "statefulsets", "rollouts", "daemonsets", "jobs", "cronjobs"]:
        group = workloads.get(kind) or {}
        if app_name in group:
            wl = group[app_name]
            containers = wl.get("containers") or {}
            if app_name in containers:
                return kind, app_name
            if isinstance(containers, dict) and len(containers) == 1:
                return kind, next(iter(containers.keys()))
    raise KeyError(f"container for app '{app_name}' not found")

def _deterministic_patch_jk(user_input: str, app_name: str, current_values: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    m_env = ENV_SET_RE.search(user_input)
    m_mem = MEM_SET_RE.search(user_input)
    m_cpu = CPU_SET_RE.search(user_input)

    if not (m_env or m_mem or m_cpu):
        return None

    try:
        wl_kind, container_key = _find_container_location(current_values, app_name)
    except Exception:
        return None

    base = {"workloads": {wl_kind: {app_name: {"containers": {container_key: {}}}}}}
    container_patch = base["workloads"][wl_kind][app_name]["containers"][container_key]

    if m_env:
        container_patch.setdefault("envs", {})
        container_patch["envs"][m_env.group("key")] = m_env.group("val")
        return base

    if m_mem:
        mib = _to_mib(int(m_mem.group("num")), m_mem.group("unit"))
        container_patch.setdefault("resources", {}).setdefault("memory", {})
        container_patch["resources"]["memory"]["limitMiB"] = mib
        container_patch["resources"]["memory"]["requestMiB"] = mib
        return base

    if m_cpu:
        pct = max(1, min(100, int(m_cpu.group("pct"))))
        container_patch.setdefault("resources", {}).setdefault("cpu", {})
        container_patch["resources"]["cpu"]["limitMilliCPU"] = pct # Basitleştirildi
        return base

    return None

def _identify_app(user_input: str) -> str:
    prompt = f"""
    Identify app name from: "{user_input}"
    Output ONLY one of: {", ".join(KNOWN_APPS)}
    """
    out = ollama_generate(prompt).strip().lower()
    out = re.sub(r"[^a-z]", "", out)
    if out in KNOWN_APPS:
        return out
    for a in KNOWN_APPS:
        if a in user_input.lower(): return a
    raise HTTPException(status_code=404, detail="App identification failed")

def _generate_llm_patch(user_input: str, schema: Dict, values: Dict) -> Dict:
    prompt = f"""
    User Request: {user_input}
    Schema: {json.dumps(schema)}
    Values: {json.dumps(values)}
    Return ONLY a JSON PATCH object. No markdown.
    """
    raw = ollama_generate(prompt)
    return extract_first_json(raw)

def _apply_memory_override(user_input: str, obj: Any):
    m = re.search(r"\bmemory\b.*\bto\b\s*(\d+)\s*mb\b", user_input.lower())
    if m:
        target = int(m.group(1))
        def walk(node):
            if isinstance(node, dict):
                if "limitMiB" in node: node["limitMiB"] = target
                if "requestMiB" in node: node["requestMiB"] = target
                for v in node.values(): walk(v)
            elif isinstance(node, list):
                for v in node: walk(v)
        walk(obj)

def validate_schema(schema, values):
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(values), key=lambda e: e.path)
    if not errors: return True, ""
    return False, str(errors[0].message)

# --- MAIN LOGIC ---
def process_message_flow(user_input: str, request_id: str):
    # 1. App Identify
    try:
        app_name = _identify_app(user_input)
    except Exception as e:
        raise_user_friendly(404, "App Not Found", str(e), request_id)

    # 2. Fetch Data
    try:
        schema, current_values = fetch_schema_and_values(app_name)
    except Exception as e:
        raise_user_friendly(500, "Fetch Failed", str(e), request_id)

    # 3. Patch (Deterministic -> LLM)
    patch = _deterministic_patch_jk(user_input, app_name, current_values)
    if not patch:
        try:
            patch = _generate_llm_patch(user_input, schema, current_values)
        except Exception as e:
            raise_user_friendly(500, "LLM Failed", str(e), request_id)

    # 4. Merge & Validate
    try:
        reject_unknown_top_level_patch_keys(schema, patch)
        merged = deep_merge(current_values, patch)
        _apply_memory_override(user_input, merged)
        
        is_valid, err = validate_schema(schema, merged)
        if not is_valid:
            raise_user_friendly(422, "Validation Failed", err, request_id)
            
        return merged
    except HTTPException:
        raise
    except Exception as e:
        raise_user_friendly(500, "Processing Error", str(e), request_id)


def process_configuration_update_jk(user_input: str, request_id: str):
    """Public entrypoint used by the API router.

    Args:
        user_input: Natural-language user request.
        request_id: Correlation id added by middleware.

    Returns:
        The merged/validated values JSON.
    """
    return process_message_flow(user_input=user_input, request_id=request_id)