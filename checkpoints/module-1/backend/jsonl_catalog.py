"""Line-oriented parsing and normalization for product JSONL records."""

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from itertools import islice
from typing import BinaryIO, Iterator

MAX_ID_CHARS = 100
MAX_DESCRIPTION_CHARS = 10_000
MAX_SEARCH_TEXT_CHARS = 20_000
MAX_RATING_COUNT = 9_223_372_036_854_775_807


@dataclass(frozen=True)
class JSONLLine:
    """One physical input line, either a JSON object or a skip reason."""

    number: int
    value: dict | None
    error: str | None = None


@dataclass(frozen=True)
class CatalogRecord:
    """Normalized database fields while retaining the original JSON object."""

    parent_asin: str
    title: str
    description: str
    search_text: str
    category: str | None
    price: Decimal | None
    average_rating: Decimal | None
    rating_number: int | None
    raw_json: dict


def iter_jsonl_lines(source: BinaryIO, limit: int = 200) -> Iterator[JSONLLine]:
    """Read at most ``limit`` physical lines; zero means stream to EOF.

    A physical-line limit makes blank and malformed input count toward the
    requested slice, so the cost of a test or import remains predictable.
    """
    if limit < 0:
        raise ValueError("limit must be zero or a positive number")
    lines = islice(source, limit) if limit else source
    for number, raw_line in enumerate(lines, start=1):
        try:
            line = raw_line.decode("utf-8")
        except UnicodeDecodeError:
            yield JSONLLine(number, None, "invalid_encoding")
            continue
        if not line.strip():
            yield JSONLLine(number, None, "blank")
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            yield JSONLLine(number, None, "invalid_json")
            continue
        if not isinstance(value, dict):
            yield JSONLLine(number, None, "not_object")
            continue
        yield JSONLLine(number, value)


def _text(value: object) -> str:
    """Flatten the string forms used by catalog text fields."""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return " ".join(item.strip() for item in value if isinstance(item, str) and item.strip())
    return ""


def _number(value: object, *, minimum: Decimal | None = None,
            maximum: Decimal | None = None) -> Decimal | None:
    """Parse a finite decimal, accepting common price formatting only."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip().replace(",", "")
    text = re.sub(r"^[$€£]\s*", "", text)
    if len(text) > 64 or not re.fullmatch(r"-?\d+(?:\.\d+)?", text):
        return None
    try:
        parsed = Decimal(text)
    except InvalidOperation:
        return None
    if not parsed.is_finite() or (minimum is not None and parsed < minimum):
        return None
    if maximum is not None and parsed > maximum:
        return None
    return parsed


def normalize_product(value: dict) -> CatalogRecord:
    """Normalize known Amazon metadata fields without discarding raw input.

    A row needs a stable ``parent_asin`` of at most 100 characters and a
    non-empty ``title``. Unparseable optional numeric values remain unknown.
    """
    parent_asin = _text(value.get("parent_asin"))
    title = _text(value.get("title"))
    if not parent_asin or len(parent_asin) > MAX_ID_CHARS or not title:
        raise ValueError("record needs a parent_asin up to 100 characters and a non-empty title")

    description = _text(value.get("description"))[:MAX_DESCRIPTION_CHARS]
    features = _text(value.get("features"))[:MAX_DESCRIPTION_CHARS]
    category = _text(value.get("main_category"))
    categories = _text(value.get("categories"))[:1000]
    if not category:
        category = categories
    search_text = " ".join(
        part for part in (title, description, features, category, categories) if part
    )[:MAX_SEARCH_TEXT_CHARS]
    rating_number_value = value.get("rating_number")
    rating_number = None
    if (isinstance(rating_number_value, int) and not isinstance(rating_number_value, bool)
            and 0 <= rating_number_value <= MAX_RATING_COUNT):
        rating_number = rating_number_value
    elif isinstance(rating_number_value, str):
        digits = rating_number_value.strip().replace(",", "")
        if len(digits) <= 19 and re.fullmatch(r"\d+", digits) and int(digits) <= MAX_RATING_COUNT:
            rating_number = int(digits)

    return CatalogRecord(
        parent_asin=parent_asin,
        title=title,
        description=description,
        search_text=search_text,
        category=category or None,
        price=_number(value.get("price"), minimum=Decimal("0")),
        average_rating=_number(value.get("average_rating"), minimum=Decimal("0"), maximum=Decimal("5")),
        rating_number=rating_number,
        raw_json=value,
    )
