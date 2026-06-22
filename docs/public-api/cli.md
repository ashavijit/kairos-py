# CLI

Public API version: `0.1.0`.

The `kai` command is backed by `kairos.cli.app:main`.

## Commands

```bash
kai version
kai doctor
kai new ./orders-api
kai generate module Orders --path ./src/orders_api
kai generate provider Orders --path ./src/orders_api
kai generate controller Orders --path ./src/orders_api
```

## Python API

```python
from pathlib import Path

from kairos.cli.commands import create_project, generate_artifact


create_project(Path("./orders-api"))
generated = generate_artifact("controller", "Orders", Path("./orders-api/src/orders_api"))
```

## Generated App Shape

```python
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
```

## Public API

- `kairos.cli.main`
- `kairos.cli.commands.doctor_report`
- `kairos.cli.commands.create_project`
- `kairos.cli.commands.generate_artifact`
- `kairos.cli.commands.run_asgi_app`
- `kairos.cli.commands.validate_asgi_import`
