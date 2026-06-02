import os
from pathlib import Path
from reportlab.pdfgen import canvas
from src.ingestion.file_detector import DocumentIngestor

def create_sample_pdf(file_path: Path):
    c = canvas.Canvas(str(file_path))
    c.drawString(100, 750, "PACKING LIST - ACME CORP")
    c.drawString(100, 730, "Date: 2024-03-15")
    c.drawString(100, 710, "PO Number: PO-2024-0891")
    c.drawString(100, 680, "Item | Qty | NCM | Weight")
    c.drawString(100, 660, "Valve | 500 | 8481.20.90 | 250kg")
    c.save()

def test_ingestion():
    sample_dir = Path("samples")
    sample_dir.mkdir(exist_ok=True)
    pdf_path = sample_dir / "sample_packing_list.pdf"
    
    print("1. Criando PDF de teste...")
    create_sample_pdf(pdf_path)
    
    print("2. Inicializando DocumentIngestor...")
    ingestor = DocumentIngestor()
    
    print("3. Executando ingestão...")
    text = ingestor.process_file(pdf_path)
    
    print("\n--- TEXTO EXTRAÍDO ---")
    print(text)
    print("----------------------\n")
    
    assert "PACKING LIST - ACME CORP" in text, "Falha na extração do título"
    assert "8481.20.90" in text, "Falha na extração do NCM"
    print("✅ Teste de extração nativa concluído com sucesso!")

if __name__ == "__main__":
    test_ingestion()
