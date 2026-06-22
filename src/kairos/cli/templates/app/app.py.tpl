from kairos import Module
from kairos.http import Controller, Get, create_asgi_app


@Controller("/health")
class HealthController:
    @Get()
    async def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(controllers=[HealthController])
class AppModule:
    pass


app = create_asgi_app(AppModule)
