from fastapi import FastAPI

app = FastAPI(title="audit-service", version="0.1.0")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "audit", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "audit",
        "domain": "audit-and-regulatory-logging",
        "sprint": "1",
    }
