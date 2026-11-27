"""AgentShield tool registry setup."""

from app.tools.registry import ToolRegistry
from app.tools.safe_tools import calculate_sum, get_system_status

registry = ToolRegistry()

registry.register("get_system_status", get_system_status)
registry.register("calculate_sum", calculate_sum)