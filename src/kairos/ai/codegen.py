from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CodegenRequest:
    """Code generation request.

    Version: 0.1.0.
    """

    name: str
    kind: str


def render_module_code(name: str) -> str:
    """Render a Kairos module source file.

    Version: 0.1.0.
    """

    class_name = "".join(part.capitalize() for part in name.replace("-", "_").split("_"))
    return f"from kairos import Module\n\n\n@Module()\nclass {class_name}Module:\n    pass\n"
