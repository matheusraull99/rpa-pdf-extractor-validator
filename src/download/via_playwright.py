"""Download autenticado via Playwright (não funciona com requests.get direto)."""
from pathlib import Path
import structlog
from playwright.sync_api import Page

log = structlog.get_logger()


class DownloadError(Exception): ...


def baixar(page: Page, trigger_selector: str, destino: Path, timeout_ms: int = 30_000) -> Path:
    """Clica no trigger e captura o download. Salva em destino e retorna o path."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    with page.expect_download(timeout=timeout_ms) as dl_info:
        page.locator(trigger_selector).click()
    download = dl_info.value
    download.save_as(str(destino))

    if not destino.exists() or destino.stat().st_size < 1024:
        raise DownloadError(f"PDF inválido (vazio ou < 1KB): {destino}")
    with destino.open("rb") as f:
        head = f.read(5)
    if head != b"%PDF-":
        raise DownloadError(f"Arquivo não é PDF: header={head!r}")

    log.info("pdf_downloaded", path=str(destino), size=destino.stat().st_size)
    return destino
