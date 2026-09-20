"""A deliberately small JSON Schema subset (ADR-022).

Supported keywords: type, required, properties, additionalProperties, enum, items.
Everything else in a schema (description, title, x-decision, $schema) is ignored here.
Richer checks, such as cross-file references, live in kit/config.py where the error can
name the config key. If this file needs a seventh keyword, stop and reconsider.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List

from . import ROOT

SCHEMA_DIR = ROOT / "schema"

_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "null": type(None),
}


def load_schema(name: str) -> dict:
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text())


def _type_ok(value: Any, expected: str) -> bool:
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[expected])


def validate(value: Any, schema: dict, path: str = "") -> List[str]:
    """Return a list of human-readable errors; empty means valid."""
    errors: List[str] = []
    where = path or "(root)"

    expected = schema.get("type")
    if expected is not None:
        options = expected if isinstance(expected, list) else [expected]
        if not any(_type_ok(value, t) for t in options):
            errors.append(f"{where}: expected {' or '.join(options)}, got {type(value).__name__}")
            return errors

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} is not one of {schema['enum']}")

    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{where}: missing required key '{key}'")
        extra = schema.get("additionalProperties", True)
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if key in props:
                errors.extend(validate(child, props[key], child_path))
            elif extra is False:
                errors.append(f"{where}: unknown key '{key}'")
            elif isinstance(extra, dict):
                errors.extend(validate(child, extra, child_path))

    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(value):
            errors.extend(validate(item, schema["items"], f"{path}[{i}]"))

    return errors


def decision_points(schema: dict | None = None, path: str = "") -> List[dict]:
    """Walk the profile schema and return every x-decision annotation with its key path."""
    if schema is None:
        schema = load_schema("profile")
    found: List[dict] = []
    if "x-decision" in schema:
        found.append({"key": path, "enum": schema.get("enum"), **schema["x-decision"]})
    for key, child in schema.get("properties", {}).items():
        found.extend(decision_points(child, f"{path}.{key}" if path else key))
    items = schema.get("items")
    if isinstance(items, dict):
        found.extend(decision_points(items, path))
    return found
