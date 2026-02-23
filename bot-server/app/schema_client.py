import requests
from fastapi import HTTPException
from .config import SCHEMA_SERVICE_URL, VALUES_SERVICE_URL


def fetch_schema_and_values(app_name: str):
    try:
        schema = requests.get(f"{SCHEMA_SERVICE_URL}/{app_name}", timeout=10).json()
        values = requests.get(f"{VALUES_SERVICE_URL}/{app_name}", timeout=10).json()
        return schema, values
    except Exception as e:
        raise HTTPException(500, f"Failed to fetch schema/values: {e}")