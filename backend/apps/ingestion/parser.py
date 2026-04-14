import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Optional


REQUIRED_COLUMNS = {"amount", "date", "description"}


@dataclass
class ParsedRow:
    amount: Decimal
    date: date
    description: str
    external_id: Optional[str] = None
    category: Optional[str] = None
    raw: dict = None


@dataclass
class ParseResult:
    rows: list[ParsedRow]
    errors: list[dict]
    file_hash: str


def _parse_amount(value: str) -> Decimal:
    cleaned = value.strip().replace("R$", "").replace(" ", "")
    # Detecta formato: se tem vírgula como decimal (PT-BR: 1.234,56)
    if "," in cleaned and "." in cleaned:
        # Formato PT-BR: 1.234,56 → remove ponto, troca vírgula por ponto
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned and "." not in cleaned:
        # Só vírgula: 1234,56 → troca por ponto
        cleaned = cleaned.replace(",", ".")
    # Se só tem ponto (1234.56 ou 3200.00) → deixa como está
    return Decimal(cleaned)


def _parse_date(value: str) -> date:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            from datetime import datetime
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date: {value}")


def compute_file_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def parse_csv(content: bytes, column_map: dict) -> ParseResult:
    """
    column_map: {"amount": "Valor", "date": "Data", "description": "Histórico", ...}
    Maps canonical field names to actual CSV column headers.
    """
    rows = []
    errors = []
    file_hash = compute_file_hash(content)

    text = content.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))

    if not reader.fieldnames:
        return ParseResult(rows=[], errors=[{"row": 0, "error": "Empty or invalid CSV"}], file_hash=file_hash)

    for i, raw_row in enumerate(reader, start=2):
        try:
            amount_col = column_map.get("amount", "amount")
            date_col = column_map.get("date", "date")
            desc_col = column_map.get("description", "description")

            amount = _parse_amount(raw_row[amount_col])
            parsed_date = _parse_date(raw_row[date_col])
            description = raw_row[desc_col].strip()

            external_id = None
            if "external_id" in column_map:
                external_id = raw_row.get(column_map["external_id"])

            category = None
            if "category" in column_map:
                category = raw_row.get(column_map["category"])

            rows.append(ParsedRow(
                amount=amount,
                date=parsed_date,
                description=description,
                external_id=external_id,
                category=category,
                raw=dict(raw_row),
            ))
        except (KeyError, InvalidOperation, ValueError) as e:
            errors.append({"row": i, "error": str(e)})

    return ParseResult(rows=rows, errors=errors, file_hash=file_hash)
