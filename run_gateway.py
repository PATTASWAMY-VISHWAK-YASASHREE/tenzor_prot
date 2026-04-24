"""Quick launcher that loads .env and starts uvicorn."""
import os
from pathlib import Path

env_path = Path(__file__).parent / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if key:
            os.environ.setdefault(key, value)

if __name__ == "__main__":
    import uvicorn  # noqa: E402
    uvicorn.run(
        "services.llm_gateway.app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
    )
