# Configuration

Public API version: `0.1.0`.

Configuration is loaded from ordered sources. Later sources override earlier ones.

## Imports

```python
from pathlib import Path

from kairos.config import (
    ConfigField,
    ConfigProfile,
    ConfigProfiles,
    ConfigSchema,
    ConfigValueType,
    DotEnvConfigSource,
    EnvironmentConfigSource,
    load_config,
    load_profiled_config,
)
```

## Load From Mappings And Files

```python
from pathlib import Path

from kairos.config import DotEnvConfigSource, load_config


config = load_config(
    {"APP_ENV": "local", "PORT": "8000"},
    DotEnvConfigSource(Path(".env"), required=False),
)

app_env = config.require("APP_ENV")
port = config.get_int("PORT", 8000)
```

## Validate With A Schema

```python
from kairos.config import ConfigField, ConfigSchema, ConfigValueType, load_config


schema = ConfigSchema(
    fields=(
        ConfigField("PORT", ConfigValueType.INTEGER),
        ConfigField("DEBUG", ConfigValueType.BOOLEAN, required=False, default="false"),
    )
)

config = load_config({"PORT": "8080", "DEBUG": "true"}, schema=schema)
```

## Environment Variables

```python
from kairos.config import EnvironmentConfigSource, load_config


config = load_config(EnvironmentConfigSource(prefix="APP_", strip_prefix=True))
```

## Profiles

```python
from kairos.config import ConfigProfile, ConfigProfiles, load_profiled_config


profiles = ConfigProfiles(
    base={"DATABASE_POOL_SIZE": "5"},
    profiles=(
        ConfigProfile("local", {"DATABASE_URL": "sqlite://"}),
        ConfigProfile("prod", {"DATABASE_POOL_SIZE": "20"}),
    ),
)

config = load_profiled_config(profiles, "prod")
```

## Secret Redaction

```python
from kairos.config import load_config


config = load_config({"API_KEY": "secret", "APP_ENV": "prod"})

assert config.redacted() == {"API_KEY": "***", "APP_ENV": "prod"}
```

## Failure Behavior

- Missing required values raise `MissingConfigError`.
- Invalid integer or boolean parsing raises `InvalidConfigError`.
- Invalid dotenv lines raise `InvalidConfigError`.
- Unknown profiles raise `InvalidConfigError`.

## Public API

- `Config`
- `ConfigField`
- `ConfigProfile`
- `ConfigProfiles`
- `ConfigSchema`
- `ConfigSource`
- `ConfigValueType`
- `DotEnvConfigSource`
- `EnvironmentConfigSource`
- `MappingConfigSource`
- `load_config`
- `load_config_sources`
- `load_profiled_config`
- `is_secret_key`
- `redact_mapping`
- `redact_value`
- `ConfigError`
- `MissingConfigError`
- `InvalidConfigError`
