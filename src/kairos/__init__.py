"""Public Kairos API.

Version: 0.1.0.
"""

from kairos.config import (
    Config,
    ConfigError,
    ConfigField,
    ConfigSchema,
    ConfigValueType,
    InvalidConfigError,
    MissingConfigError,
    load_config,
)
from kairos.core import KairosApplication
from kairos.core.bootstrap import bootstrap_application
from kairos.core.diagnostics import ApplicationDiagnostics, describe_application
from kairos.core.errors import (
    DuplicateModuleError,
    InvalidModuleError,
    KairosError,
    ModuleCycleError,
)
from kairos.core.runtime import RuntimeEnvironment, detect_runtime
from kairos.di import (
    CircularDependencyError,
    Container,
    DependencyInjectionError,
    DuplicateProviderError,
    InjectionToken,
    MissingProviderError,
    ProviderConfigurationError,
    ProviderDefinition,
    ProviderScope,
    provide,
)
from kairos.modules import Module, ModuleDefinition

__version__ = "0.1.0"

__all__ = [
    "ApplicationDiagnostics",
    "CircularDependencyError",
    "Config",
    "ConfigError",
    "ConfigField",
    "ConfigSchema",
    "ConfigValueType",
    "Container",
    "DependencyInjectionError",
    "DuplicateModuleError",
    "DuplicateProviderError",
    "InjectionToken",
    "InvalidConfigError",
    "InvalidModuleError",
    "KairosApplication",
    "KairosError",
    "MissingConfigError",
    "MissingProviderError",
    "Module",
    "ModuleCycleError",
    "ModuleDefinition",
    "ProviderConfigurationError",
    "ProviderDefinition",
    "ProviderScope",
    "RuntimeEnvironment",
    "__version__",
    "bootstrap_application",
    "describe_application",
    "detect_runtime",
    "load_config",
    "provide",
]
