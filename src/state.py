from typing import Literal

from typing_extensions import NotRequired, TypedDict


Intent = Literal[
    "order_status",
    "delivery_tracking",
    "policy_query",
    "refund_request",
    "refund_status",
    "general_query",
    "unsupported",
]

Route = Literal[
    "order_status",
    "delivery_tracking",
    "policy_query",
    "refund_request",
    "refund_status",
    "general_query",
    "unsupported",
    "clarification",
]

RefundAction = Literal["initiation", "eligibility"]

ClarificationReason = Literal[
    "multiple_intents",
    "ambiguous_request",
    "missing_request",
]


class InputState(TypedDict):
    """Public input contract for the ResolveAI v0.2 graph."""

    query: str


class SupportState(TypedDict):
    """Internal state shared across nodes during graph execution."""

    query: str
    normalized_query: NotRequired[str]
    intent: NotRequired[Intent | None]
    route: NotRequired[Route]
    refund_action: NotRequired[RefundAction | None]
    clarification_reason: NotRequired[ClarificationReason | None]
    response: NotRequired[str]


class OutputState(TypedDict):
    """Public output contract for the ResolveAI v0.2 graph."""

    query: str
    intent: Intent | None
    response: str
