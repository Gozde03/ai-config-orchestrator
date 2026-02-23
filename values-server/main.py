import argparse
import json
import os
from fastapi import FastAPI, HTTPException, Request
import uvicorn

app = FastAPI(title="Values Service")

# Allow configuration via env/CLI and make it available even when the module is imported
VALUES_DIR = os.getenv("VALUES_DIR", "/data/values")
app.state.values_dir = VALUES_DIR

@app.get("/{app_name}")
def get_values(app_name: str, request: Request):
    # Expect files like: chat.value.json
    filename = f"{app_name}.value.json"
    values_dir = getattr(request.app.state, "values_dir", VALUES_DIR)
    path = os.path.join(values_dir, filename)

    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Values not found")

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read values: {e}")

def main():
    global VALUES_DIR
    parser = argparse.ArgumentParser()
    parser.add_argument("--values-dir", default="/data/values")
    parser.add_argument("--listen", default="0.0.0.0:5002")
    args = parser.parse_args()

    VALUES_DIR = args.values_dir
    app.state.values_dir = VALUES_DIR
    host, port = args.listen.rsplit(":", 1)
    uvicorn.run(app, host=host, port=int(port), log_level="info")

if __name__ == "__main__":
    main()