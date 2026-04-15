import pytest
from decimal import Decimal
from datetime import date
from apps.ingestion.parser import parse_csv, _parse_amount, _parse_date


class TestParseAmount:

    def test_simple_decimal_dot(self):
        assert _parse_amount("1500.00") == Decimal("1500.00")

    def test_ptbr_format_with_comma_decimal(self):
        assert _parse_amount("1.500,00") == Decimal("1500.00")

    def test_comma_only_decimal(self):
        assert _parse_amount("800,00") == Decimal("800.00")

    def test_strips_currency_symbol(self):
        assert _parse_amount("R$ 3.200,00") == Decimal("3200.00")

    def test_large_amount(self):
        assert _parse_amount("10.000,00") == Decimal("10000.00")


class TestParseDate:

    def test_iso_format(self):
        assert _parse_date("2025-04-01") == date(2025, 4, 1)

    def test_brazilian_format(self):
        assert _parse_date("01/04/2025") == date(2025, 4, 1)

    def test_invalid_date_raises(self):
        with pytest.raises(ValueError):
            _parse_date("not-a-date")


class TestParseCSV:

    def test_basic_csv_parsing(self):
        content = b"Data,Valor,Historico\n2025-04-01,1500.00,Pagamento Silva\n2025-04-05,800.00,Tarifa\n"
        column_map = {"amount": "Valor", "date": "Data", "description": "Historico"}
        result = parse_csv(content, column_map)
        assert len(result.rows) == 2
        assert len(result.errors) == 0
        assert result.rows[0].amount == Decimal("1500.00")
        assert result.rows[0].date == date(2025, 4, 1)
        assert result.rows[0].description == "Pagamento Silva"

    def test_empty_csv_returns_error(self):
        result = parse_csv(b"", {})
        assert len(result.errors) > 0

    def test_file_hash_generated(self):
        content = b"Data,Valor,Historico\n2025-04-01,100.00,Test\n"
        column_map = {"amount": "Valor", "date": "Data", "description": "Historico"}
        result = parse_csv(content, column_map)
        assert result.file_hash is not None
        assert len(result.file_hash) == 64

    def test_invalid_row_captured_as_error(self):
        content = b"Data,Valor,Historico\n2025-04-01,NOT_A_NUMBER,Test\n"
        column_map = {"amount": "Valor", "date": "Data", "description": "Historico"}
        result = parse_csv(content, column_map)
        assert len(result.errors) == 1
        assert result.errors[0]["row"] == 2
