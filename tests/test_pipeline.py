"""Testes de regressão do pipeline."""
import pytest
from pathlib import Path

from src.pipeline import processar
from pydantic import ValidationError

DATA = Path(__file__).resolve().parent.parent / "data"


def test_pdf_valido_passa():
    res = processar(str(DATA / "exemplo.pdf"))
    assert res["cpf"] == "12345678909"
    assert res["valor"] == 1450.00


def test_pdf_sem_cpf_falha():
    with pytest.raises(ValidationError):
        processar(str(DATA / "exemplo_sem_cpf.pdf"))
