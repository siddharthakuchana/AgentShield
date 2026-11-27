"""Safe mock tools for AgentShield."""

def get_system_status() -> dict:
    """Return a simulated system status."""
    return {
        "status": "operational",
        "message": "This is mock system data.",
    }


def calculate_sum(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b