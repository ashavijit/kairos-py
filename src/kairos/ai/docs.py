from __future__ import annotations


def render_api_doc(name: str, description: str) -> str:
    """Render a small API documentation section.

    Version: 0.1.0.
    """

    return f"## {name}\n\n{description}\n"
