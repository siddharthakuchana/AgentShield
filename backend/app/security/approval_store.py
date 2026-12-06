"""In-memory approval request store for AgentShield."""

from app.security.approval import ApprovalRequest


class ApprovalStore:
    """Store and retrieve approval requests by their unique ID."""

    def __init__(self):
        self._requests: dict[str, ApprovalRequest] = {}

    def create(self, request: ApprovalRequest) -> ApprovalRequest:
        """Save a new approval request."""

        if request.approval_id in self._requests:
            raise ValueError("Approval request already exists.")

        self._requests[request.approval_id] = request
        return request

    def get(self, approval_id: str) -> ApprovalRequest:
        """Retrieve an approval request."""

        request = self._requests.get(approval_id)

        if request is None:
            raise ValueError("Approval request not found.")

        return request

    def list_requests(self) -> list[ApprovalRequest]:
        """Return all stored approval requests."""

        return list(self._requests.values())

    def save(self, request: ApprovalRequest) -> ApprovalRequest:
        """Save changes to an existing approval request."""

        if request.approval_id not in self._requests:
            raise ValueError("Approval request not found.")

        self._requests[request.approval_id] = request
        return request
