from __future__ import annotations

from dataclasses import dataclass

from kairos.core.application import KairosApplication


@dataclass(frozen=True, slots=True)
class ApplicationDiagnostics:
    """Diagnostic summary for a bootstrapped Kairos application.

    Version: 0.1.0.
    """

    root_module: str
    modules: tuple[str, ...]
    providers: tuple[str, ...]
    controllers: tuple[str, ...]
    started: bool

    def as_dict(self) -> dict[str, object]:
        """Return diagnostics as a JSON-ready dictionary.

        Version: 0.1.0.
        """

        return {
            "root_module": self.root_module,
            "modules": list(self.modules),
            "providers": list(self.providers),
            "controllers": list(self.controllers),
            "started": self.started,
        }


def describe_application(application: KairosApplication) -> ApplicationDiagnostics:
    """Describe a bootstrapped Kairos application.

    Version: 0.1.0.
    """

    return ApplicationDiagnostics(
        root_module=_name(application.root_module),
        modules=tuple(_name(module) for module in application.modules),
        providers=tuple(_name(token) for token in application.container.provider_tokens()),
        controllers=tuple(_name(controller) for controller in application.module_graph.controllers),
        started=application.started,
    )


def _name(value: object) -> str:
    return str(getattr(value, "__name__", repr(value)))
