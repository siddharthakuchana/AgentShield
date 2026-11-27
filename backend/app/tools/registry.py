"""Registry for AgentShield tools."""

from typing import Callable, Any


class ToolRegistry:
    """Register and retrieve tools available to agents."""

    def __init__(self):
        self._tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, func: Callable[..., Any]) -> None:
        """Register a tool by name."""
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        self._tools[name] = func

    def get(self, name: str) -> Callable[..., Any]:
        """Retrieve a registered tool."""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")

        return self._tools[name]

    def list_tools(self) -> list[str]:
        """Return names of registered tools."""
        return list(self._tools.keys())