import requests
from typing import Optional
from fastapi import HTTPException
from .config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_OPTIONS

def ollama_generate(prompt: str) -> str:
    """
    Ollama API'sini en uyumlu şekilde çağırır.
    Fallback mekanizması içerir (generate -> chat -> v1).
    """
    endpoints = [
        ("generate", f"{OLLAMA_URL}/api/generate"),
        ("chat", f"{OLLAMA_URL}/api/chat"),
    ]

    last_err = None

    for kind, url in endpoints:
        try:
            payload = {
                "model": OLLAMA_MODEL,
                "stream": False,
                "options": OLLAMA_OPTIONS,
            }
            
            if kind == "generate":
                payload["prompt"] = prompt
            else:
                payload["messages"] = [{"role": "user", "content": prompt}]

            r = requests.post(url, json=payload, timeout=300)

            # Endpoint yoksa (404) diğerini dene
            if r.status_code == 404:
                continue

            # Model yok hatasını yakala
            if r.status_code in (400, 404, 500):
                try:
                    err_resp = r.json()
                    err_msg = str(err_resp.get("error", "")).lower()
                    if "model" in err_msg and "not found" in err_msg:
                        raise HTTPException(500, f"Ollama model not found: {err_msg}")
                except ValueError:
                    pass
            
            r.raise_for_status()
            data = r.json()
            
            if kind == "generate":
                return data.get("response", "")
            else:
                return (data.get("message") or {}).get("content", "")

        except HTTPException:
            raise
        except Exception as e:
            last_err = e
            continue

    # Hiçbiri çalışmadıysa
    raise HTTPException(500, f"Ollama generate failed: {last_err}")