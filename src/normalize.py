import re

from src.state import SupportState


_WHITESPACE_RE = re.compile(r"\s+")

_PUNCTUATION_TRANSLATION = str.maketrans(
    {
        "\u2018": "'",  # Left single quotation mark
        "\u2019": "'",  # Right single quotation mark
        "\u02bc": "'",  # Modifier letter apostrophe
        "\u201c": '"',  # Left double quotation mark
        "\u201d": '"',  # Right double quotation mark
        "\u2013": "-",  # En dash
        "\u2014": "-",  # Em dash
    }
)


def normalize_text(query: str) -> str:
    """Normalize customer text while preserving words and sentence boundaries."""
    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    standardized = query.translate(_PUNCTUATION_TRANSLATION)
    folded = standardized.strip().casefold()
    return _WHITESPACE_RE.sub(" ", folded)


def normalize_query(state: SupportState) -> dict[str, str]:
    """Return a partial update containing the normalized query."""
    return {"normalized_query": normalize_text(state["query"])}
