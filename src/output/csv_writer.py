import csv
from pathlib import Path
from loguru import logger
from datetime import datetime
from src.output.schemas.compliance_result import PackingListDocument

class CSVWriter:
    def __init__(self, output_file: str = "outputs/audit_report.csv"):
        self.output_file = Path(output_file)
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.headers = [
            "processed_at",
            "source_file",
            "document_type",
            "status",
            "po_number",
            "issuer",
            "total_weight_kg",
            "total_items_qty",
            "rules_triggered",
            "critical_violations"
        ]
        
        # Initialize file with headers if it doesn't exist
        if not self.output_file.exists():
            with open(self.output_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)

    def write_row(self, doc: PackingListDocument, violations: list, original_filename: str):
        status = "REJECTED" if violations else "APPROVED"
        rules_triggered = "; ".join([v.rule_id for v in violations])
        critical_count = sum(1 for v in violations if v.is_critical)
        
        row = [
            datetime.now().isoformat(),
            original_filename,
            "PACKING_LIST",
            status,
            doc.header.po_number or "",
            doc.header.issuer or "",
            doc.total_weight_kg or "",
            doc.total_qty or sum(i.qty for i in doc.items),
            rules_triggered,
            critical_count
        ]
        
        with open(self.output_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)
            
        logger.info(f"Audit log appended to {self.output_file}")
