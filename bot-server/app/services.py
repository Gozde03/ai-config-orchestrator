import requests
from typing import Tuple, Dict, Any
from fastapi import HTTPException
from .config import SCHEMA_SERVICE_URL, VALUES_SERVICE_URL


def fetch_schema_and_values(app_name: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    try:
        s = requests.get(f"{SCHEMA_SERVICE_URL}/{app_name}", timeout=10)
        if s.status_code == 404:
            raise HTTPException(status_code=404, detail="Schema not found")
        s.raise_for_status()
        schema = s.json()

        v = requests.get(f"{VALUES_SERVICE_URL}/{app_name}", timeout=10)
        if v.status_code == 404:
            raise HTTPException(status_code=404, detail="Values not found")
        v.raise_for_status()
        values = v.json()

        return schema, values

    except HTTPException:
        raise

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=500,
            detail="Schema/Values service timeout"
        )

    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=500,
            detail="Schema/Values service unreachable"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch schema/values: {e}"
        )