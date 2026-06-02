import pdfplumber
from pathlib import Path
from loguru import logger
from dataclasses import dataclass
from typing import Optional

@dataclass
class ExtractionResult:
    text: str
    markdown_content: str
    is_scanned: bool
    page_count: int
    confidence_score: Optional[float] = None

class PDFExtractor:
    def __init__(self, char_threshold_per_page: int = 50):
        """
        Args:
            char_threshold_per_page: Se uma página tiver menos caracteres que isso,
                                     é considerada uma imagem digitalizada (scanned).
        """
        self.char_threshold = char_threshold_per_page

    def extract(self, file_path: Path) -> ExtractionResult:
        """
        Extrai texto do PDF e detecta se é um documento escaneado (imagem).
        """
        logger.info(f"Extracting content from {file_path}")
        
        full_text = []
        is_scanned = False
        
        try:
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                markdown_lines = []
                
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text(x_tolerance=1, y_tolerance=1)
                    
                    if text:
                        full_text.append(text)
                        # Removemos o texto da string markdown principal para dar prioridade à tabela
                        # mas mantemos o texto inicial
                        lines = text.split('\n')
                        
                        # Extrai tabelas visualmente
                        tables = page.extract_tables()
                        if not tables:
                            markdown_lines.extend(lines)
                        else:
                            # Se achou tabela, vamos reconstruir a página com a tabela em Markdown puro
                            table_strings = []
                            for table in tables:
                                if not table: continue
                                for row_idx, row in enumerate(table):
                                    # Limpa Nones da row
                                    clean_row = [str(cell).replace('\n', ' ').strip() if cell else "" for cell in row]
                                    row_str = "| " + " | ".join(clean_row) + " |"
                                    table_strings.append(row_str)
                                    # Cria separador do header
                                    if row_idx == 0:
                                        sep = "| " + " | ".join(["---"] * len(clean_row)) + " |"
                                        table_strings.append(sep)
                                table_strings.append("\n")
                            
                            # Para simplificar, quando achamos tabela, colocamos o texto inicial que vem antes e a tabela
                            markdown_lines.append(f"## Conteúdo da Página {i+1}")
                            markdown_lines.append(text) # fallback do texto
                            markdown_lines.append("### Tabela Estruturada Detectada")
                            markdown_lines.extend(table_strings)
                    else:
                        logger.warning(f"Page {i+1} has no text. Might be scanned.")
                        is_scanned = True
                        
                combined_text = "\n\n".join(full_text)
                combined_markdown = "\n".join(markdown_lines)
                
                # Check if overall text density is very low
                if len(combined_text) < (page_count * self.char_threshold):
                    logger.warning("Low text density detected across document. Marking as scanned.")
                    is_scanned = True

                return ExtractionResult(
                    text=combined_text,
                    markdown_content=combined_markdown if not is_scanned else combined_text,
                    is_scanned=is_scanned,
                    page_count=page_count,
                    confidence_score=1.0 if not is_scanned else 0.0
                )
                
        except Exception as e:
            logger.error(f"Failed to extract PDF {file_path}: {str(e)}")
            raise
