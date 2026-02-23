import argparse
import json
import os
from fastapi import FastAPI, HTTPException, Request
import uvicorn

app = FastAPI(title="Schema Service")
# Allow configuration via env/CLI and make it available even when the module is imported
SCHEMA_DIR = os.getenv("SCHEMA_DIR", "/data/schemas")
app.state.schema_dir = SCHEMA_DIR

@app.get("/{app_name}")
def get_schema(app_name: str, request: Request):
    # Expect files like: chat.schema.json
    filename = f"{app_name}.schema.json"
    schema_dir = getattr(request.app.state, "schema_dir", SCHEMA_DIR)
    path = os.path.join(schema_dir, filename)

    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Schema not found")

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read schema: {e}")

def main():
    global SCHEMA_DIR
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema-dir", default="/data/schemas")
    parser.add_argument("--listen", default="0.0.0.0:5001")
    args = parser.parse_args()

    SCHEMA_DIR = args.schema_dir
    app.state.schema_dir = SCHEMA_DIR
    host, port = args.listen.rsplit(":", 1)
    uvicorn.run(app, host=host, port=int(port), log_level="info")

if __name__ == "__main__":
    main()