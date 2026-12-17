from typing_extensions import NotRequired, TypedDict


class SupportState(TypedDict):
    """Typed state schema flowing through the ResolveAI v0.1 workflow."""

    query: str
    response: NotRequired[str]
