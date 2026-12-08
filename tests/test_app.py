from fastapi.testclient import TestClient

import claris


class Echo:
    def invoke(self, inputs):
        return f"Echo: {inputs['query']}"


def test_health_endpoint():
    app = claris.serve(Echo(), input_key="query")
    response = TestClient(app.asgi_app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "framework": "claris"}


def test_invoke_endpoint_maps_input_key():
    app = claris.serve(Echo(), input_key="query")
    response = TestClient(app.asgi_app).post("/api/invoke", json={"message": "Claris"})
    assert response.status_code == 200
    assert response.json() == {"output": "Echo: Claris"}


def test_empty_message_is_rejected():
    app = claris.serve(Echo(), input_key="query")
    response = TestClient(app.asgi_app).post("/api/invoke", json={"message": " "})
    assert response.status_code == 422


def test_branding_can_be_disabled():
    app = claris.serve(Echo(), branding=False)
    response = TestClient(app.asgi_app).get("/")
    assert response.status_code == 200
    assert 'id="claris-footer" hidden' in response.text


def test_invalid_runnable_is_rejected():
    try:
        claris.serve(object())
    except TypeError as exc:
        assert "invoke() or ainvoke()" in str(exc)
    else:
        raise AssertionError("Expected TypeError")


def test_async_runnable_is_supported():
    class AsyncEcho:
        async def ainvoke(self, inputs):
            return f"Async: {inputs['query']}"

    app = claris.serve(AsyncEcho(), input_key="query")
    response = TestClient(app.asgi_app).post("/api/invoke", json={"message": "hello"})
    assert response.status_code == 200
    assert response.json() == {"output": "Async: hello"}
