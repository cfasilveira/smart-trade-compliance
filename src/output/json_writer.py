import json
from pathlib import Path
from loguru import logger
from src.output.schemas.compliance_result import PackingListDocument

class JSONWriter:
    def __init__(self, output_dir: str = "outputs/json"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write(self, doc: PackingListDocument, violations: list, original_filename: str) -> Path:
        output_path = self.output_dir / f"{Path(original_filename).stem}.json"
        
        # Estrutura unificada de auditoria
        output_data = {
            "source_file": original_filename,
            "document_type": "PACKING_LIST",
            "compliance": {
                "status": "REJECTED" if violations else "APPROVED",
                "violations": [
                    {
                        "rule_id": v.rule_id,
                        "description": v.description,
                        "is_critical": v.is_critical
                    } for v in violations
                ]
            },
            "document_data": doc.model_dump()
        }
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
            
        logger.info(f"JSON output saved to {output_path}")
        return output_path
