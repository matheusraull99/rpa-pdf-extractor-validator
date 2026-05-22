"""Gera PDFs sintéticos com diferentes defeitos pra testar o pipeline."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parents[2] / "data"; OUT.mkdir(exist_ok=True)


def pdf_valido(path: Path):
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica", 12)
    c.drawString(80, 800, "COMPROVANTE DE PROTOCOLO INSS")
    c.drawString(80, 760, "Nome: João da Silva")
    c.drawString(80, 740, "CPF: 123.456.789-09")
    c.drawString(80, 720, "Data: 12/03/2025")
    c.drawString(80, 700, "Valor: R$ 1.450,00")
    c.drawString(80, 680, "Protocolo: BR-2025-0312-ABCDE-001")
    c.save()


def pdf_sem_cpf(path: Path):
    c = canvas.Canvas(str(path), pagesize=A4)
    c.drawString(80, 800, "COMPROVANTE"); c.drawString(80, 760, "Valor: R$ 500,00"); c.drawString(80, 740, "Data: 10/01/2025"); c.drawString(80, 720, "Protocolo: BR-2025-0110-XYZ-002")
    c.save()


def pdf_vazio(path: Path):
    c = canvas.Canvas(str(path), pagesize=A4); c.save()


if __name__ == "__main__":
    pdf_valido(OUT / "exemplo.pdf")
    pdf_sem_cpf(OUT / "exemplo_sem_cpf.pdf")
    pdf_vazio(OUT / "exemplo_vazio.pdf")
    print(f"3 PDFs gerados em {OUT}")
