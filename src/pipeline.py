import time
from pathlib import Path
from loguru import logger

from src.ingestion.file_detector import DocumentIngestor
from src.llm.entity_extractor import EntityExtractor
from rules.deterministic.packing_list_rules import PackingListRulesEngine
from src.output.json_writer import JSONWriter
from src.output.csv_writer import CSVWriter

class CompliancePipeline:
    def __init__(self):
        logger.info("Initializing Smart Trade Compliance Pipeline...")
        self.ingestor = DocumentIngestor()
        self.extractor = EntityExtractor()
        self.rules_engine = PackingListRulesEngine()
        self.json_writer = JSONWriter()
        self.csv_writer = CSVWriter()

    def process_document(self, file_path: str | Path):
        file_path = Path(file_path)
        filename = file_path.name
        start_time = time.time()
        
        logger.info(f"=== STARTING PROCESSING: {filename} ===")
        
        try:
            # Layer 1: Ingestion (extração nativa + geração de Markdown algorítmico)
            ingestion = self.ingestor.process_file(file_path)
            
            # Layer 2/3: Extraction & Rules (Single-Pass LLM)
            # A LLM recebe o Markdown Semântico (gerado por Python, não por LLM)
            # e extrai as entidades diretamente para JSON tipado
            doc = self.extractor.extract(ingestion.semantic_markdown)
            violations = self.rules_engine.validate(doc)
            
            # Layer 4: Output Generation
            self.json_writer.write(doc, violations, filename)
            self.csv_writer.write_row(doc, violations, filename)
            
            elapsed = time.time() - start_time
            status = "REJECTED" if violations else "APPROVED"
            logger.info(f"=== FINISHED PROCESSING: {filename} | STATUS: {status} | TIME: {elapsed:.2f}s ===")
            
            return {
                "success": True,
                "filename": filename,
                "status": status,
                "violations": violations,
                "elapsed": elapsed,
                "po_number": doc.header.po_number if doc.header else "N/A"
            }
            
        except Exception as e:
            logger.error(f"Pipeline failed for {filename}: {str(e)}")
            return {
                "success": False,
                "filename": filename,
                "error": str(e)
            }
