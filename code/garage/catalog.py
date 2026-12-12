"""The showroom catalogue: agent specs stored as JSON files, validated on load."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .contracts import AgentSpec

NAME = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
# Tools the platform knows how to govern. Anything else is refused at load time.
KNOWN_TOOLS = {"Read", "Glob", "Grep", "Edit", "Write", "Bash", "WebSearch", "WebFetch"}
EFFORTS = {"low", "medium", "high", "xhigh", "max"}


class CatalogError(ValueError):
    pass


def parse_spec(data: dict) -> AgentSpec:
    name = data.get("name", "")
    if not NAME.match(name):
        raise CatalogError(f"bad agent name: {name!r}")
    for key in ("description", "prompt"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise CatalogError(f"{name}: '{key}' is required")
    tools = tuple(data.get("tools", []))
    unknown = set(tools) - KNOWN_TOOLS
    if unknown:
        raise CatalogError(f"{name}: unknown tools {sorted(unknown)}")
    effort = data.get("effort", "medium")
    if effort not in EFFORTS:
        raise CatalogError(f"{name}: bad effort {effort!r}")
    budget = float(data.get("max_budget_usd", 1.0))
    turns = int(data.get("max_turns", 20))
    if not (0 < budget <= 50) or not (0 < turns <= 200):
        raise CatalogError(f"{name}: budget or turn limit out of range")
    return AgentSpec(
        name=name,
        description=data["description"],
        prompt=data["prompt"],
        tools=tools,
        model=data.get("model", "claude-opus-5-5"),
        max_turns=turns,
        max_budget_usd=budget,
        effort=effort,
    )


class Catalog:
    def __init__(self, specs: dict[str, AgentSpec]):
        self._specs = specs

    @classmethod
    def from_folder(cls, folder: str | Path) -> "Catalog":
        specs = {}
        for path in sorted(Path(folder).glob("*.json")):
            spec = parse_spec(json.loads(path.read_text(encoding="utf-8")))
            if spec.name in specs:
                raise CatalogError(f"duplicate agent name: {spec.name}")
            specs[spec.name] = spec
        return cls(specs)

    def get(self, name: str) -> AgentSpec:
        try:
            return self._specs[name]
        except KeyError:
            raise CatalogError(f"no such agent: {name!r}") from None

    def names(self) -> list[str]:
        return sorted(self._specs)
