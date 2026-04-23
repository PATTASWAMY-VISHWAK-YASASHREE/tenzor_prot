from fastapi.testclient import TestClient

from services.llm_gateway.app.main import app

client = TestClient(app)


def test_llm_testing_console_ui_route_returns_html_issue_na() -> None:
    response = client.get("/ui/llm-testing-console")

    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "LLM Gateway Testing Console" in response.text
    assert "Run classify" in response.text
