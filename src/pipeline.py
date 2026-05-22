"""Pipeline: parse -> validação -> quarentena automática."""
from __future__ import annotations
import shutil
from pathlib import Path

import structlog
import typer
from pydantic import ValidationError

from .parse.extrator import ParseError, extrair_campos, extrair_texto
from .validate.schemas import Comprovante

log = structlog.get_logger()
ROOT = Path(__file__).resolve().parents[1]
QUARENTENA = ROOT / "data" / "quarantine"


def quarentenar(pdf_path: Path, motivo: str) -> Path:
    dest = QUARENTENA / motivo
    dest.mkdir(parents=True, exist_ok=True)
    novo = dest / pdf_path.name
    shutil.copy(pdf_path, novo)
    log.warning("quarantined", motivo=motivo, path=str(novo))
    return novo


def processar(pdf_path: str) -> dict:
    p = Path(pdf_path)
    if not p.exists():
        raise FileNotFoundError(p)
    try:
        texto = extrair_texto(p)
        campos = extrair_campos(texto)
    except ParseError as e:
        quarentenar(p, "parse_fail")
        raise
    try:
        comp = Comprovante(**campos)
        log.info("valid_pdf", **comp.model_dump(mode="json"))
        return comp.model_dump(mode="json")
    except ValidationError as e:
        quarentenar(p, "validation_fail")
        log.error("validation_error", errors=e.errors(), campos=campos)
        raise


if __name__ == "__main__":
    typer.run(processar)
