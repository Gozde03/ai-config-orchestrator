 > Fully local. No external LLM APIs are used.
# AI Config Orchestrator (Local LLM + Schema Safety)

Safely update microservice configuration values using natural language.

AI Config Orchestrator is a local, AI-assisted configuration management system that:
- interprets a natural language request (e.g. "set tournament service memory to 1024mb"),
- generates a minimal JSON PATCH (deterministic first, LLM fallback),
- deep-merges it into the current configuration,
- validates the final result against JSON Schema (Draft 2020-12),
- returns the fully preserved configuration (no unrelated fields dropped).

---

## Key Highlights

- Deterministic-first patching (regex-based for critical updates)
- LLM fallback for flexible natural language handling
- Strict JSON Schema validation (Draft 2020-12)
- Non-destructive deep merge strategy
- Fully containerized architecture (Docker Compose)
- Local LLM execution (privacy-safe, no external API dependency)

---

## Why This Exists

Editing large JSON configuration files manually is error-prone and risky.

This system provides:
- Safe, schema-enforced updates
- Deterministic handling for common operations
- AI-assisted flexibility for complex requests
- Protection against destructive configuration mutations

---

## Architecture

Services:

- **bot-server** – Orchestrator (routing, patching, merge, validation, error handling)
- **schema-server** – Serves JSON Schemas
- **values-server** – Serves current configuration values
- **ollama** – Local LLM runtime (Qwen 2.5 3B-Instruct)

All services are containerized and orchestrated via Docker Compose.

---

## End-to-End Flow

1. Identify target application: `chat` | `matchmaking` | `tournament`
2. Fetch schema + current configuration
3. Generate PATCH
   - Deterministic regex patch for known patterns (memory, CPU, env updates)
   - Otherwise LLM generates PATCH-only JSON
4. Deep merge into existing values
5. Validate against JSON Schema
6. Return validated full configuration

---

## Quickstart

```bash
docker compose up -d --build
docker compose ps
```

You should see published ports similar to:

- 0.0.0.0:5003->5003/tcp (bot-server)
- 0.0.0.0:5001->5001/tcp (schema-server)
- 0.0.0.0:5002->5002/tcp (values-server)
- 0.0.0.0:11434->11434/tcp (ollama)

---

## Tests

> Requirements: Docker + Docker Compose installed.

### 1) Valid request: set tournament memory (deterministic)

```bash
curl -sS -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"set tournament service memory to 1024mb"}' \
| python3 -m json.tool | head -n 60
```

Expected:
- HTTP 200
- Output JSON contains:
  - "limitMiB": 1024
  - "requestMiB": 1024

Optional verification:

```bash
curl -sS -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"set tournament service memory to 1024mb"}' > /tmp/out.json

jq '.. | select(type=="object" and has("limitMiB") and has("requestMiB"))' /tmp/out.json
```

### 2) Valid request: lower CPU limit of chat to 80%

```bash
curl -sS -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"lower cpu limit of chat service to %80"}' \
| python3 -m json.tool | head -n 80
```

Expected:
- HTTP 200
- `workloads.deployments.chat.containers.chat.resources.cpu.limitMilliCPU` is updated.

### 3) Invalid app: payment (should return 404)

```bash
curl -sS -i -X POST http://localhost:5003/message \
  -H "Content-Type: application/json" \
  -d '{"input":"set payment service memory to 256mb"}' \
| head -n 30
```

Expected:
- HTTP 404 Not Found
- Structured error JSON including:
  - request_id
  - title: "App Not Found"

---

## Troubleshooting

### curl: (7) Failed to connect to localhost:5003

1) Confirm ports are published:

```bash
docker compose ps
```

If ports are not mapped (e.g. only `5003/tcp`), recreate containers:

```bash
docker compose down --remove-orphans
docker compose up -d --build --force-recreate
```

2) Check logs:

```bash
docker compose logs --no-color --tail=200 bot-server
```

---

### Ollama model not found

If `GET /api/tags` returns an empty model list:

```bash
docker compose up -d ollama
docker compose run --rm ollama-pull
```

Then retry the tests.

---

## Tech Stack

- Python 3.11
- FastAPI
- JSON Schema (Draft 2020-12)
- Docker & Docker Compose
- Ollama (Qwen 2.5 3B-Instruct)

---

## Design Philosophy

- Deterministic logic is preferred for high-risk updates.
- LLM output is treated as a proposal, never as truth.
- Schema validation is the final authority.
- No destructive mutations.
- Clear, structured error responses.

---

This project demonstrates production-oriented thinking in AI-assisted configuration management systems.