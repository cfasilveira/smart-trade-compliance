import os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def create_pdf(filename: str, title: str, po_number: str, items: list, total_weight: str):
    sample_dir = Path("samples")
    sample_dir.mkdir(exist_ok=True)
    file_path = sample_dir / filename
    
    c = canvas.Canvas(str(file_path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, title)
    
    c.setFont("Helvetica", 12)
    c.drawString(100, 770, f"Date: 2024-04-10")
    c.drawString(100, 750, f"PO Number: {po_number}")
    c.drawString(100, 730, "Issuer: Global Logistics Inc.")
    
    # Table Header
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 680, "Item Name        | Qty  | NCM Code   | Weight")
    c.line(100, 675, 500, 675)
    
    # Table Rows
    c.setFont("Helvetica", 12)
    y = 650
    for item in items:
        c.drawString(100, y, item)
        y -= 25
        
    c.line(100, y+10, 500, y+10)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, y - 20, f"Total Weight: {total_weight}")
    
    c.save()
    print(f"Gerado: {filename}")

def main():
    print("Gerando PDFs de teste...")
    
    # 1. Documento Válido (Tudo correto)
    create_pdf(
        "01_packing_list_valid.pdf",
        "PACKING LIST - COMPLIANT",
        "PO-2024-1001",
        [
            "Steel Pipes      | 100  | 7304.19.00 | 5000kg",
            "Valves           | 50   | 8481.80.99 | 250kg"
        ],
        "5250kg"
    )
    
    # 2. Documento Inválido - NCM Incorreto (menos dígitos)
    create_pdf(
        "02_packing_list_invalid_ncm.pdf",
        "PACKING LIST - NCM ERROR",
        "PO-2024-1002",
        [
            "Rubber Hoses     | 200  | 4009.11    | 150kg",  # NCM incompleto
            "Filters          | 100  | 8421.29.90 | 80kg"
        ],
        "230kg"
    )
    
    # 3. Documento Inválido - Divergência de Peso (Calculado != Declarado)
    create_pdf(
        "03_packing_list_weight_divergence.pdf",
        "PACKING LIST - WEIGHT ERROR",
        "PO-2024-1003",
        [
            "Copper Wires     | 1000 | 8544.49.00 | 1200kg",
            "Connectors       | 500  | 8536.90.90 | 300kg"
        ],
        "2000kg"  # O total real é 1500kg
    )
    
    # 4. Documento Inválido - Múltiplos Erros
    create_pdf(
        "04_packing_list_multiple_errors.pdf",
        "PACKING LIST - MULTI ERRORS",
        "PO-2024-1004",
        [
            "Plastic Pallets  | 50   | 392390     | 400kg", # NCM incompleto (6 dígitos)
            "Nylon Ropes      | 100  | 5607.50.11 | 50kg"
        ],
        "4500kg" # Peso declarado absurdamente diferente (450 kg real vs 4500 kg declarado)
    )

if __name__ == "__main__":
    main()
