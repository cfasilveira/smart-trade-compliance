from pathlib import Path
from loguru import logger
from dataclasses import dataclass
from .pdf_extractor import PDFExtractor, ExtractionResult
from .ocr_handler import OCRHandler

@dataclass
class IngestionResult:
    """Resultado da ingestão contendo texto bruto e Markdown Semântico gerado algoritmicamente."""
    raw_text: str
    semantic_markdown: str
    is_scanned: bool

class DocumentIngestor:
    """
    Orquestra a ingestão de um documento, decidindo entre extração nativa ou OCR.
    Retorna tanto o texto bruto quanto o Markdown Semântico gerado por Python (sem LLM).
    """
    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.ocr_handler = OCRHandler()

    def process_file(self, file_path: Path | str) -> IngestionResult:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        logger.info(f"Starting ingestion for {file_path.name}")
        
        # Step 1: Attempt native PDF extraction (inclui geração de Markdown algorítmico)
        result = self.pdf_extractor.extract(file_path)
        
        # Step 2: Fallback to OCR if deemed scanned or empty
        if result.is_scanned:
            logger.info(f"{file_path.name} is a scanned document. Falling back to OCR.")
            ocr_text = self.ocr_handler.extract_from_scanned_pdf(file_path)
            return IngestionResult(
                raw_text=ocr_text,
                semantic_markdown=ocr_text,  # OCR não gera markdown, passa texto puro
                is_scanned=True
            )
            
        logger.info(f"Successfully extracted {file_path.name} with algorithmic Markdown.")
        return IngestionResult(
            raw_text=result.text,
            semantic_markdown=result.markdown_content,
            is_scanned=False
        )
