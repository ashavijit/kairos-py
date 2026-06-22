from kairos import Module
from kairos.http import Controller, Get
from kairos.testing import assert_json, assert_status, create_http_test_client


def test_http_test_client_serves_asgi_app() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[HealthController])
    class AppModule:
        pass

    client = create_http_test_client(AppModule)
    response = client.get("/health")

    assert_status(response, 200)
    assert_json(response, {"status": "ok"})
    assert response.header("content-type") == "application/json"
