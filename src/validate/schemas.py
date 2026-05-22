"""Schemas pydantic com regras de negócio."""
from __future__ import annotations
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator


class Comprovante(BaseModel):
    cpf: str = Field(min_length=11, max_length=11)
    valor: float = Field(gt=0)
    data_emissao: date
    numero_protocolo: str = Field(min_length=8)

    @field_validator("cpf")
    @classmethod
    def cpf_so_digitos(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("CPF deve ter só dígitos")
        return v

    @field_validator("data_emissao", mode="before")
    @classmethod
    def parse_data(cls, v):
        if isinstance(v, str) and "/" in v:
            return datetime.strptime(v, "%d/%m/%Y").date()
        return v
