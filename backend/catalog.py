"""Load a small demo catalog or an explicitly mapped user-provided CSV."""

import csv
import os
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Product:
    """A normalized product with an ID, name, description, and optional fields.

    None for category, price, or on_sale means the source value is unknown.
    Price uses Decimal so filtering does not depend on binary float rounding.
    """

    id: str
    name: str
    description: str
    category: str | None
    price: Decimal | None
    on_sale: bool | None


@dataclass(frozen=True)
class Catalog:
    """Products, mapped field names, and a label identifying their source.

    Mapped fields enable filters, but individual products may still have
    unknown values for those fields.
    """

    products: list[Product]
    fields: frozenset[str]
    label: str


DEMO_PATH = Path(__file__).parent / "demo_products.csv"
COLUMN_NAMES = ("id", "name", "description", "category", "price", "on_sale")


def load_catalog() -> Catalog:
    """Load the demo by default, or map an explicitly configured CSV.

    Custom catalogs require name and description column mappings. Raises
    ValueError for missing mappings or invalid catalog content.
    """
    configured_path = os.environ.get("CATALOG_CSV", "").strip()
    if configured_path:
        path = Path(configured_path)
        # Map internal field names to actual CSV headers; never guess a schema.
        columns = {
            field: os.environ.get(f"CATALOG_COLUMN_{field.upper()}", "").strip()
            for field in COLUMN_NAMES
        }
        missing = [field for field in ("name", "description") if not columns[field]]
        if missing:
            raise ValueError(f"CSV mapping requires: {', '.join('CATALOG_COLUMN_' + f.upper() for f in missing)}")
        label = "Custom CSV"
    else:
        path = DEMO_PATH
        columns = {field: field for field in COLUMN_NAMES}
        label = "Demo catalog"
    return read_catalog(path, columns, label)


def read_catalog(path: Path, columns: dict[str, str], label: str) -> Catalog:
    """Read mapped CSV rows into products, rejecting invalid input.

    `columns` maps internal fields to CSV header names; unmapped optional fields
    have no value. `label` identifies the catalog in the UI. Invalid files,
    headers, or row values raise ValueError instead of returning partial data.
    """
    if not path.is_file():
        raise ValueError(f"Catalog CSV does not exist: {path}")
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError("CSV must have a header with unique column names")
            missing = [column for column in columns.values() if column and column not in reader.fieldnames]
            if missing:
                raise ValueError(f"Mapped columns not found in CSV header: {', '.join(missing)}")
            products = []
            seen = set()
            # Line numbers include the header, so errors point to the source row.
            for line, row in enumerate(reader, start=2):
                def value(field: str) -> str:
                    return (row.get(columns.get(field, "")) or "").strip()

                name, description = value("name"), value("description")
                if not name or not description:
                    raise ValueError(f"Row {line} needs a non-empty name and description")
                # Fallback IDs are row-based and may change if rows are reordered.
                product_id = value("id") if columns.get("id") else str(line - 1)
                if not product_id or product_id in seen:
                    raise ValueError(f"Row {line} has an empty or duplicate product ID")
                seen.add(product_id)
                # Preserve missing price/sale values as unknown rather than zero
                # or false, so filters do not treat absent data as a real value.
                raw_price, raw_sale = value("price"), value("on_sale").lower()
                try:
                    price = Decimal(raw_price) if raw_price else None
                    if price is not None and (not price.is_finite() or price < 0):
                        raise InvalidOperation
                except InvalidOperation as exc:
                    raise ValueError(f"Row {line} has an invalid non-negative numeric price") from exc
                if raw_sale not in ("", "true", "false", "1", "0", "yes", "no"):
                    raise ValueError(f"Row {line} has an invalid sale flag; use true/false, yes/no or 1/0")
                sale = None if not raw_sale else raw_sale in ("true", "1", "yes")
                products.append(Product(product_id, name, description, value("category") or None, price, sale))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise ValueError(f"Could not read catalog CSV: {exc}") from exc
    if not products:
        raise ValueError("Catalog CSV contains no products")
    # Field availability describes mapped columns, even when individual rows
    # have unknown values; the API uses it to reject unsupported filters.
    return Catalog(products, frozenset(field for field, column in columns.items() if column), label)
