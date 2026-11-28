"""Authorization policy engine for AgentShield."""

from app.security.permissions import Permission, Role, ROLE_PERMISSIONS


TOOL_PERMISSIONS = {
    "get_system_status": Permission.SYSTEM_STATUS_READ,
    "calculate_sum": Permission.CALCULATE_SUM,
}


def authorize(role: Role, tool_name: str) -> bool:
    """Check whether a role is allowed to execute a tool."""
    required_permission = TOOL_PERMISSIONS.get(tool_name)

    if required_permission is None:
        return False

    allowed_permissions = ROLE_PERMISSIONS.get(role, set())

    return required_permission in allowed_permissions