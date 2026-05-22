# RPA PDF Extractor & Validator

Pipeline completo de **download → parse → validação** de PDFs gerados por sistemas web autenticados (comprovantes, notas, declarações). Pensado pra o caso real do RPA de comprovantes Bitrix24, mas genérico o suficiente pra qualquer portal.

## O problema

Robô baixa o PDF. Depois?

- O PDF veio incompleto / em branco / com layout antigo
- Algum campo essencial (valor, CPF, data) veio errado
- Sistema gerou PDF de outro registro por bug

Sem validação, esses casos ficam **escondidos por dias** até alguém abrir o anexo no CRM.

Esse projeto resolve com 3 etapas atômicas, cada uma falha de forma rastreável.

## Stack

- Playwright (download autenticado via `expect_download`)
- pdfplumber (parse texto + layout)
- pypdfium2 (renderização de página pra OCR fallback)
- pytesseract (OCR — quando PDF é imagem escaneada)
- pydantic v2 (validação tipada com regras de negócio)

## Como rodar

```bash
pip install -r requirements.txt
playwright install chromium
# Tesseract precisa instalado no SO: choco install tesseract  (Windows)

python -m src.demo.gerar_pdfs        # cria PDFs sintéticos com diferentes defeitos
python -m src.pipeline data/exemplo.pdf
pytest tests/
```

## Pipeline

```
1) DOWNLOAD (Playwright)
   page.expect_download() → download.save_as()
   verifica: tamanho > 1KB, header %PDF

2) PARSE (pdfplumber → fallback OCR)
   - Tenta pdfplumber.extract_text() primeiro
   - Se vier vazio (PDF de imagem), faz OCR com Tesseract
   - Aplica regex/posição pra capturar campos

3) VALIDATE (pydantic)
   - Campos obrigatórios presentes
   - Formato (CPF 11 dígitos, data válida, valor > 0)
   - Cruza com dados esperados (CPF do card === CPF do PDF)

Falhou em qualquer etapa → grava em data/quarantine/ e levanta exceção
classificada (DownloadError, ParseError, ValidationError) — robô principal
sabe se deve re-tentar ou abrir issue manual.
```

## Schema do comprovante (exemplo)

```python
from pydantic import BaseModel, Field, field_validator
from datetime import date

class Comprovante(BaseModel):
    cpf: str = Field(min_length=11, max_length=11)
    nome: str
    valor: float = Field(gt=0)
    data_emissao: date
    numero_protocolo: str

    @field_validator("cpf")
    def cpf_so_digitos(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("CPF deve ter só dígitos")
        return v
```

Tentar criar `Comprovante(**dados_extraidos)` faz **toda** a validação em uma linha. Erros estruturados via `ValidationError.errors()`.

## OCR fallback

```python
def extrair(pdf_path: str) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        texto = "\n".join(p.extract_text() or "" for p in pdf.pages)
    if len(texto.strip()) > 100:
        return texto
    # fallback OCR
    import pypdfium2 as pdfium, pytesseract
    pdf = pdfium.PdfDocument(pdf_path)
    return "\n".join(pytesseract.image_to_string(page.render(scale=2).to_pil(), lang="por") for page in pdf)
```

## Decisões técnicas

- **pdfplumber primeiro, OCR depois**: 90% dos PDFs governamentais têm texto nativo. OCR é 50x mais lento.
- **Tesseract lang=por**: melhor que `eng` em comprovantes brasileiros (acentos, datas dd/mm/yyyy).
- **Quarentena por tipo de erro**: pastas separadas `download_fail/`, `parse_fail/`, `validation_fail/` — facilita análise em batch.
- **Sem regex em string solta**: usa `pdfplumber.Page.extract_words()` com posição (x0, top) pra capturar campos por região, não por keyword frágil.
