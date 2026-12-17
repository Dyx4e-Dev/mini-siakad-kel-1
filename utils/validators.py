"""Helper validasi input dan aturan bisnis Mini SIAKAD."""

import math


def validate_non_empty(value: str, field_name: str) -> str:
    """Memastikan teks tidak kosong setelah di-strip."""
    cleaned = str(value).strip() if value is not None else ""
    if not cleaned:
        raise ValueError(f"{field_name} tidak boleh kosong.")
    return cleaned


def validate_score(value: float, field_name: str) -> float:
    """Memastikan nilai berada pada rentang 0 sampai 100."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} harus berupa angka.")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} harus berupa angka.") from exc
    if not math.isfinite(numeric) or numeric < 0 or numeric > 100:
        raise ValueError(f"{field_name} harus berada pada rentang 0-100.")
    return round(numeric, 2)


def validate_positive_int(value: int, field_name: str) -> int:
    """Memastikan nilai adalah bilangan bulat positif."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} harus berupa bilangan bulat.")
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} harus berupa bilangan bulat.") from exc
    if number <= 0:
        raise ValueError(f"{field_name} harus lebih dari 0.")
    return number
