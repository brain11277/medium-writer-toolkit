"""Custom Jinja filters (build prompt, template authoring rule 8)."""

from __future__ import annotations

import re
from typing import Any, Iterable, List, Sequence

# Lowercase unless first or last word. From the writer step's title-case rules:
# articles, coordinating conjunctions, and short prepositions.
_MINOR_WORDS = {
    "a", "an", "the",
    "and", "but", "or", "nor", "for", "yet", "so",
    "at", "by", "in", "of", "on", "to", "up",
}


def oxford(items: Iterable[Any], conj: str = "and") -> str:
    """Join a list as 'a, b, and c'."""
    parts = [str(i) for i in items]
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} {conj} {parts[1]}"
    return f"{', '.join(parts[:-1])}, {conj} {parts[-1]}"


def quoted_list(items: Iterable[Any], quote: str = '"') -> str:
    """Join as "a", "b", "c"."""
    return ", ".join(f"{quote}{i}{quote}" for i in items)


def charcount(value: Any) -> int:
    """Length of a rendered literal, e.g. a series title prefix plus separator."""
    return len(str(value))


def _cap(word: str) -> str:
    # Capitalize each hyphenated part: Low-Value, Over-Engineer.
    return "-".join(p[:1].upper() + p[1:] if p else p for p in word.split("-"))


def titlecase(text: str) -> str:
    """Title case per the source writer rules.

    First and last word always capitalized. Articles, coordinating conjunctions and short
    prepositions lowercase unless first or last. Everything else capitalized, including short
    verbs and adverbs. The word after a colon is capitalized.
    """
    words = text.split()
    out: List[str] = []
    after_colon = False
    for i, word in enumerate(words):
        core = re.sub(r"^[^\w]+|[^\w]+$", "", word).lower()
        first_or_last = i == 0 or i == len(words) - 1
        if first_or_last or after_colon or core not in _MINOR_WORDS:
            lead = re.match(r"^[^\w]*", word).group(0)
            out.append(lead + _cap(word[len(lead):]))
        else:
            out.append(word.lower())
        after_colon = word.endswith(":")
    return " ".join(out)


def pct(value: float, digits: int = 0) -> str:
    """Format a fraction as a percentage: 0.05 -> '5%'."""
    return f"{value * 100:.{digits}f}%"


def range_words(value: Sequence[int], unit: str = "") -> str:
    """Render [1600, 1900] as '1,600 to 1,900'."""
    lo, hi = value[0], value[1]
    text = f"{lo:,} to {hi:,}"
    return f"{text} {unit}".rstrip()


def md_table(rows: Sequence[dict], columns: Sequence[str] | None = None, headers: Sequence[str] | None = None) -> str:
    """Render a list of dicts as a markdown table."""
    rows = list(rows)
    if not rows:
        return ""
    cols = list(columns) if columns else list(rows[0].keys())
    heads = list(headers) if headers else cols

    def cell(v: Any) -> str:
        if isinstance(v, (list, tuple)):
            v = ", ".join(str(x) for x in v)
        return str(v).replace("|", "\\|").replace("\n", " ")

    lines = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in heads) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(cell(r.get(c, "")) for c in cols) + " |")
    return "\n".join(lines)


FILTERS = {
    "oxford": oxford,
    "quoted_list": quoted_list,
    "charcount": charcount,
    "titlecase": titlecase,
    "pct": pct,
    "range_words": range_words,
    "md_table": md_table,
}
