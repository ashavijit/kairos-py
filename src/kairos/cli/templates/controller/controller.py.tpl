from kairos.http import Controller, Get


@Controller("/{{ route }}")
class {{ class_name }}Controller:
    @Get()
    async def list(self) -> dict[str, str]:
        return {"status": "ok"}
