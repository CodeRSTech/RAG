"""Load a small demo catalog or an explicitly mapped user-provided CSV."""

import csv
import os
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    description: str
    category: str | None
    price: Decimal | None
    on_sale: bool | None


@dataclass(frozen=True)
class Catalog:
    products: list[Product]
    fields: frozenset[str]
    label: str


DEMO_PATH = Path(__file__).parent / "demo_products.csv"
COLUMN_NAMES = ("id", "name", "description", "category", "price", "on_sale")


def load_catalog() -> Catalog:
    configured_path = os.environ.get("CATALOG_CSV", "").strip()
    if configured_path:
        path = Path(configured_path)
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
            for line, row in enumerate(reader, start=2):
                def value(field: str) -> str:
                    return (row.get(columns.get(field, "")) or "").strip()

                name, description = value("name"), value("description")
                if not name or not description:
                    raise ValueError(f"Row {line} needs a non-empty name and description")
                product_id = value("id") if columns.get("id") else str(line - 1)
                if not product_id or product_id in seen:
                    raise ValueError(f"Row {line} has an empty or duplicate product ID")
                seen.add(product_id)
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
    return Catalog(products, frozenset(field for field, column in columns.items() if column), label)
