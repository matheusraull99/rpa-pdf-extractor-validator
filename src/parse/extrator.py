"""Parse de PDF com fallback OCR."""
from __future__ import annotations
import re
from pathlib import Path

import pdfplumber
import structlog

log = structlog.get_logger()


class ParseError(Exception): ...


def extrair_texto(pdf_path: Path) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        texto = "\n".join(p.extract_text() or "" for p in pdf.pages)
    if len(texto.strip()) > 100:
        log.info("parse_native", path=str(pdf_path), chars=len(texto))
        return texto
    return _ocr(pdf_path)


def _ocr(pdf_path: Path) -> str:
    try:
        import pypdfium2 as pdfium
        import pytesseract
    except ImportError as e:
        raise ParseError(f"OCR indisponível: {e}")
    pdf = pdfium.PdfDocument(str(pdf_path))
    chunks = []
    for page in pdf:
        img = page.render(scale=2).to_pil()
        chunks.append(pytesseract.image_to_string(img, lang="por"))
    texto = "\n".join(chunks)
    log.info("parse_ocr", path=str(pdf_path), chars=len(texto))
    return texto


# Regex robustos pra campos comuns
RE_CPF = re.compile(r"(\d{3}\.?\d{3}\.?\d{3}-?\d{2})")
RE_VALOR = re.compile(r"R\$\s*([\d\.,]+)")
RE_DATA = re.compile(r"(\d{2}/\d{2}/\d{4})")
RE_PROTO = re.compile(r"(?:protocolo|n[º°]\s*)\s*[:\-]?\s*([A-Z0-9\-\.]{8,})", re.IGNORECASE)


def extrair_campos(texto: str) -> dict:
    if m := RE_CPF.search(texto): cpf = re.sub(r"\D", "", m.group(1))
    else: cpf = None
    return {
        "cpf": cpf,
        "valor": (lambda m: float(m.group(1).replace(".", "").replace(",", ".")) if m else None)(RE_VALOR.search(texto)),
        "data_emissao": (lambda m: m.group(1) if m else None)(RE_DATA.search(texto)),
        "numero_protocolo": (lambda m: m.group(1) if m else None)(RE_PROTO.search(texto)),
    }
