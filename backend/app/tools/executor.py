
"""Controlled, role-authorized, and approval-aware tool execution."""

from typing import Any

from app.tools import registry
from app.tools.schemas import (
    CalculateSumArguments,
    GetSystemStatusArguments,
)
from app.security.permissions import Role
from app.security.policy import authorize
from app.security.policy_evaluator import evaluate_agent_policy
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)
from app.security.approval_service import approval_service
from app.security.audit import AuditEventType, AuditOutcome
from app.security.audit_service import audit_service


TOOL_SCHEMAS = {
    "calculate_sum": CalculateSumArguments,
    "get_system_status": GetSystemStatusArguments,
}


def execute_tool(
    name: str,
    arguments: dict[str, Any],
    role: Role,
    agent_id: str,
    provenance: InstructionProvenance | None = None,
    approval_id: str | None = None,
) -> Any:
    """Authorize, verify approval if required, validate, and execute."""

    # 1. Check role-level authorization.
    if not authorize(role, name):
        reason = (
            f"Role '{role.value}' is not authorized "
            f"to execute '{name}'."
        )

        audit_service.record_event(
            event_type=AuditEventType.AUTHORIZATION,
            outcome=AuditOutcome.DENIED,
            agent_id=agent_id,
            tool_name=name,
            arguments=arguments,
            reason=reason,
            approval_id=approval_id,
        )

        audit_service.record_event(
            event_type=AuditEventType.ACTION_BLOCKED,
            outcome=AuditOutcome.DENIED,
            agent_id=agent_id,
            tool_name=name,
            arguments=arguments,
            reason=reason,
            approval_id=approval_id,
        )

        raise PermissionError(reason)

    # 2. Default to a direct user instruction if provenance is omitted.
    if provenance is None:
        provenance = InstructionProvenance(
            source=InstructionSource.USER,
            trusted=True,
            description="Direct user request",
        )

    # 3. Check policy and provenance before considering approval.
    allowed, reason = evaluate_agent_policy(
        agent_id=agent_id,
        tool_name=name,
        provenance=provenance,
    )

    approval_verified = False

    # 4. If policy rejects due to high risk, require an approval ID.
    if not allowed:
        if "High-risk action requires approval." not in reason:
            audit_service.record_event(
                event_type=AuditEventType.AUTHORIZATION,
                outcome=AuditOutcome.DENIED,
                agent_id=agent_id,
                tool_name=name,
                arguments=arguments,
                reason=reason,
                approval_id=approval_id,
            )

            audit_service.record_event(
                event_type=AuditEventType.ACTION_BLOCKED,
                outcome=AuditOutcome.DENIED,
                agent_id=agent_id,
                tool_name=name,
                arguments=arguments,
                reason=reason,
                approval_id=approval_id,
            )

            raise PermissionError(
                f"Agent '{agent_id}' policy rejected tool '{name}': {reason}"
            )

        if approval_id is None:
            audit_service.record_event(
                event_type=AuditEventType.AUTHORIZATION,
                outcome=AuditOutcome.DENIED,
                agent_id=agent_id,
                tool_name=name,
                arguments=arguments,
                reason=reason,
            )

            audit_service.record_event(
                event_type=AuditEventType.ACTION_BLOCKED,
                outcome=AuditOutcome.DENIED,
                agent_id=agent_id,
                tool_name=name,
                arguments=arguments,
                reason=reason,
            )

            raise PermissionError(
                f"Agent '{agent_id}' policy rejected tool '{name}': {reason}"
            )

    # 5. Retrieve the registered tool.
    tool = registry.get(name)

    # 6. Validate the arguments against the tool schema.
    schema = TOOL_SCHEMAS.get(name)

    if schema is None:
        reason = f"No argument schema defined for tool '{name}'."

        audit_service.record_event(
            event_type=AuditEventType.ACTION_BLOCKED,
            outcome=AuditOutcome.DENIED,
            agent_id=agent_id,
            tool_name=name,
            arguments=arguments,
            reason=reason,
            approval_id=approval_id,
        )

        raise ValueError(reason)

    validated_arguments = schema.model_validate(arguments)
    clean_arguments = validated_arguments.model_dump()

    # 7. Consume approval only after role, policy, and argument checks.
    if not allowed:
        approval_service.consume_approval(
            approval_id=approval_id,
            tool_name=name,
            arguments=clean_arguments,
            agent_id=agent_id,
        )

        approval_verified = True

    # 8. Re-evaluate policy with the verified approval.
    allowed, reason = evaluate_agent_policy(
        agent_id=agent_id,
        tool_name=name,
        provenance=provenance,
        approval_verified=approval_verified,
    )

    audit_service.record_event(
        event_type=AuditEventType.AUTHORIZATION,
        outcome=(
            AuditOutcome.ALLOWED
            if allowed
            else AuditOutcome.DENIED
        ),
        agent_id=agent_id,
        tool_name=name,
        arguments=clean_arguments,
        reason=reason,
        approval_id=approval_id,
    )

    if not allowed:
        audit_service.record_event(
            event_type=AuditEventType.ACTION_BLOCKED,
            outcome=AuditOutcome.DENIED,
            agent_id=agent_id,
            tool_name=name,
            arguments=clean_arguments,
            reason=reason,
            approval_id=approval_id,
        )

        raise PermissionError(
            f"Agent '{agent_id}' policy rejected tool '{name}': {reason}"
        )

    # 9. Record that execution is beginning.
    audit_service.record_event(
        event_type=AuditEventType.TOOL_EXECUTION,
        outcome=AuditOutcome.ALLOWED,
        agent_id=agent_id,
        tool_name=name,
        arguments=clean_arguments,
        reason="Tool execution started after authorization.",
        approval_id=approval_id,
    )

    # 10. Execute and record the outcome.
    try:
        result = tool(**clean_arguments)

    except Exception as exc:
        audit_service.record_event(
            event_type=AuditEventType.EXECUTION_RESULT,
            outcome=AuditOutcome.FAILURE,
            agent_id=agent_id,
            tool_name=name,
            arguments=clean_arguments,
            reason=f"Tool execution failed: {type(exc).__name__}",
            approval_id=approval_id,
            execution_result="Execution failed.",
        )
        raise

    audit_service.record_event(
        event_type=AuditEventType.EXECUTION_RESULT,
        outcome=AuditOutcome.SUCCESS,
        agent_id=agent_id,
        tool_name=name,
        arguments=clean_arguments,
        reason="Tool executed successfully.",
        approval_id=approval_id,
        execution_result=str(result),
    )

    return result
