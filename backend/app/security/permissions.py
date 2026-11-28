"""Permission definitions for AgentShield."""

from enum import Enum


class Role(str, Enum):
    """Available agent roles."""

    ADMIN = "admin"
    READ_ONLY = "read_only"
    CALCULATOR = "calculator"


class Permission(str, Enum):
    """Available tool permissions."""

    SYSTEM_STATUS_READ = "system_status_read"
    CALCULATE_SUM = "calculate_sum"

"""Role-to-permission assignments."""

ROLE_PERMISSIONS = {
    Role.ADMIN: {
        Permission.SYSTEM_STATUS_READ,
        Permission.CALCULATE_SUM,
    },
    Role.READ_ONLY: {
        Permission.SYSTEM_STATUS_READ,
    },
    Role.CALCULATOR: {
        Permission.CALCULATE_SUM,
    },
}