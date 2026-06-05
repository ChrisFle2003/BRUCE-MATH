from __future__ import annotations

from typing import Any


def render_template(template: dict[str, Any], slots: dict[str, Any], result: int | float) -> str:
    text = template.get("text", "{a} mal {b} ergibt {result}.")
    format_values = dict(slots)
    format_values["result"] = result
    return text.format(**format_values)
