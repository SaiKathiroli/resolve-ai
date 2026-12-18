import re
from typing import cast, get_args

from src.state import ClarificationReason, Intent, RefundAction, Route, SupportState


VALID_ROUTES: frozenset[str] = frozenset(get_args(Route))

_CLAUSE_SPLIT_RE = re.compile(r"[.?!;]+|\b(?:and|also)\b")

_POLICY_PATTERNS = (
    re.compile(r"\b(?:return|refund|shipping|delivery|cancellation|exchange)\s+polic(?:y|ies)\b"),
    re.compile(r"\b(?:company|store)\s+polic(?:y|ies)\b"),
)

_REFUND_STATUS_PATTERNS = (
    re.compile(r"\brefund\s+status\b"),
    re.compile(r"\bstatus\s+of\s+(?:my\s+)?refund\b"),
    re.compile(
        r"\b(?:has|is)\s+(?:my\s+)?refund\s+(?:been\s+)?"
        r"(?:processed|issued|approved|completed|sent|credited)\b"
    ),
    re.compile(r"\bwhen\s+will\s+i\s+(?:receive|get)\s+(?:my\s+)?refund\b"),
    re.compile(r"\bwhere\s+is\s+(?:my\s+)?refund\b"),
    re.compile(r"\b(?:check|track)\s+(?:my\s+)?refund(?:\s+status)?\b"),
)

_REFUND_ELIGIBILITY_PATTERNS = (
    re.compile(r"\b(?:am\s+i|is\s+(?:my\s+)?order)\s+eligible\s+for\s+(?:a\s+)?refund\b"),
    re.compile(r"\brefund\s+eligibility\b"),
    re.compile(r"\b(?:can|could|may)\s+i\s+(?:get|receive|have|request)\s+(?:a\s+)?refund\b"),
    re.compile(r"\bdo\s+i\s+qualify\s+for\s+(?:a\s+)?refund\b"),
)

_REFUND_INITIATION_PATTERNS = (
    re.compile(
        r"\b(?:i\s+want|i\s+need|i'd\s+like|i\s+would\s+like|please\s+give\s+me"
        r"|request(?:ing)?|initiate|start|process)\s+(?:a\s+)?refund\b"
    ),
    re.compile(r"\brefund\s+(?:my\s+)?(?:order|purchase|item|payment)\b"),
)

_DELIVERY_TRACKING_PATTERNS = (
    re.compile(r"\btrack\s+(?:my\s+)?(?:order|package|parcel|shipment|delivery)\b"),
    re.compile(r"\b(?:delivery|shipment|shipping|package|parcel)\s+(?:status|tracking|update|progress)\b"),
    re.compile(r"\btracking\s+(?:number|info|information|details|status)\b"),
    re.compile(
        r"\bwhen\s+will\s+(?:my\s+)?(?:order|package|parcel|shipment|delivery|item)"
        r"\s+(?:arrive|be\s+delivered|get\s+here)\b"
    ),
    re.compile(r"\bwhere\s+is\s+(?:my\s+)?(?:package|parcel|shipment|delivery)\b"),
    re.compile(r"\bexpected\s+(?:delivery|arrival)\b"),
)

_ORDER_STATUS_PATTERNS = (
    re.compile(r"\bwhere\s+is\s+(?:my\s+)?order\b"),
    re.compile(r"\b(?:check|view|find|look\s+up|lookup|show)\s+(?:my\s+)?order\b"),
    re.compile(r"\border\s+(?:status|details|update|info|information)\b"),
    re.compile(r"\bstatus\s+of\s+(?:my\s+)?order\b"),
)

_GREETING_PATTERNS = (
    re.compile(r"\b(?:hi|hello|hey|greetings|good\s+morning|good\s+afternoon|good\s+evening)\b"),
)

_CAPABILITY_PATTERNS = (
    re.compile(r"\bwhat\s+can\s+you\s+(?:help(?:\s+me)?\s+with|do)\b"),
    re.compile(r"\bhow\s+can\s+you\s+help(?:\s+me)?\b"),
    re.compile(r"\bwhat\s+(?:do\s+you\s+do|services\s+do\s+you\s+offer|are\s+your\s+capabilities)\b"),
)

_MISSING_REQUEST_PATTERNS = (
    re.compile(
        r"^(?:please\s+)?(?:help(?:\s+me)?|i\s+need\s+help|assist(?:\s+me)?"
        r"|support|can\s+you\s+help(?:\s+me)?)\s*[.!?]*$"
    ),
)

_AMBIGUOUS_SUPPORT_PATTERNS = (
    re.compile(r"\bord-\d+\b"),
    re.compile(r"\b(?:order|refund|return|shipping|delivery|package|parcel|shipment|policy|tracking)\b"),
)


def _matches_any(text: str, patterns: tuple[re.Pattern[str], ...]) -> bool:
    return any(pattern.search(text) for pattern in patterns)


def _classify_clause(clause: str) -> tuple[Intent | None, RefundAction | None, bool]:
    """Match a clause by precedence and flag incidental greetings."""
    if _matches_any(clause, _POLICY_PATTERNS):
        return "policy_query", None, False
    if _matches_any(clause, _REFUND_STATUS_PATTERNS):
        return "refund_status", None, False
    if _matches_any(clause, _REFUND_ELIGIBILITY_PATTERNS):
        return "refund_request", "eligibility", False
    if _matches_any(clause, _REFUND_INITIATION_PATTERNS):
        return "refund_request", "initiation", False
    if _matches_any(clause, _DELIVERY_TRACKING_PATTERNS):
        return "delivery_tracking", None, False
    if _matches_any(clause, _ORDER_STATUS_PATTERNS):
        return "order_status", None, False
    if _matches_any(clause, _CAPABILITY_PATTERNS):
        return "general_query", None, False
    if _matches_any(clause, _GREETING_PATTERNS):
        return "general_query", None, True
    return None, None, False


def _classification_update(
    *,
    intent: Intent | None,
    route: Route,
    refund_action: RefundAction | None = None,
    clarification_reason: ClarificationReason | None = None,
) -> dict[str, object]:
    return {
        "intent": intent,
        "route": route,
        "refund_action": refund_action,
        "clarification_reason": clarification_reason,
    }


def classify_intent(state: SupportState) -> dict[str, object]:
    """Classify the normalized query and return the four routing fields."""
    normalized_query = state.get("normalized_query")
    if not isinstance(normalized_query, str) or not normalized_query.strip():
        raise ValueError("Missing or empty 'normalized_query' in state.")

    candidates = (part.strip(" ,") for part in _CLAUSE_SPLIT_RE.split(normalized_query))
    clauses = [clause for clause in candidates if clause] or [normalized_query]
    matches = [_classify_clause(clause) for clause in clauses]
    substantive_matches = [
        (intent, action)
        for intent, action, is_greeting in matches
        if intent is not None and not is_greeting
    ]
    greeting_matches = [
        (intent, action)
        for intent, action, is_greeting in matches
        if intent is not None and is_greeting
    ]
    effective_matches = substantive_matches or greeting_matches

    if effective_matches:
        intents = {intent for intent, _ in effective_matches}
        refund_actions = {action for _, action in effective_matches if action is not None}
        if len(intents) > 1 or len(refund_actions) > 1:
            return _classification_update(
                intent=None,
                route="clarification",
                clarification_reason="multiple_intents",
            )

        selected_intent = next(iter(intents))
        return _classification_update(
            intent=selected_intent,
            route=selected_intent,
            refund_action=next(iter(refund_actions), None),
        )

    if _matches_any(normalized_query, _MISSING_REQUEST_PATTERNS):
        return _classification_update(
            intent=None,
            route="clarification",
            clarification_reason="missing_request",
        )
    if _matches_any(normalized_query, _AMBIGUOUS_SUPPORT_PATTERNS):
        return _classification_update(
            intent=None,
            route="clarification",
            clarification_reason="ambiguous_request",
        )
    return _classification_update(intent="unsupported", route="unsupported")


def route_query(state: SupportState) -> Route:
    """Return the route written by the classifier."""
    route = state.get("route")
    if not isinstance(route, str) or route not in VALID_ROUTES:
        raise ValueError(f"Invalid or missing internal route identifier: {route!r}")
    return cast(Route, route)
