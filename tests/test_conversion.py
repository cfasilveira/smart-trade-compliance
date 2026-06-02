import os
from pathlib import Path
from src.ingestion.file_detector import DocumentIngestor
from src.conversion.markdown_converter import MarkdownConverter

def test_conversion():
    sample_dir = Path("samples")
    pdf_path = sample_dir / "sample_packing_list.pdf"
    
    if not pdf_path.exists():
        print("Run test_ingestion.py first to generate the sample PDF.")
        return

    print("1. Ingerindo o documento...")
    ingestor = DocumentIngestor()
    raw_text = ingestor.process_file(pdf_path)
    
    print("\n2. Convertendo para Markdown Semântico via Ollama...")
    converter = MarkdownConverter()
    
    markdown_result = converter.convert(raw_text)
    
    print("\n--- MARKDOWN SEMÂNTICO GERADO ---")
    print(markdown_result)
    print("---------------------------------\n")
    
    assert "PACKING LIST" in markdown_result.upper(), "Document type not identified"
    assert "8481.20.90" in markdown_result, "NCM not preserved"
    print("✅ Teste de conversão semântica concluído com sucesso!")

if __name__ == "__main__":
    test_conversion()
