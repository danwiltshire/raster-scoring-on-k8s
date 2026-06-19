## Usage

### Prerequisites

```bash
uv sync
pre-commit install
```

Then run this project using Docker Compose.

```bash
docker compose up --watch
```

### Submit a job (points near London/SE England, covered by the N51 E000 tile)

```bash
curl -X POST http://localhost:8000/jobs \
    -H "Content-Type: application/json" \
    -d '{"points": [{"id": 1, "lat": 51.5, "lon": 0.1}, {"id": 2, "lat": 51.3, "lon": -0.2}]}'
```

### Poll until done

```bash
curl http://localhost:8000/jobs/abc123 | jq
```
