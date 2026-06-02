import os
from pathlib import Path
from src.llm.entity_extractor import EntityExtractor
from rules.deterministic.packing_list_rules import PackingListRulesEngine

def test_extraction_and_rules():
    print("1. Carregando o Markdown gerado do teste anterior...")
    # Vamos mockar o Markdown que já validamos antes para poupar tempo de LLM
    markdown_mock = """
# Packing List - ACME CORP

## Informações de Cabeçalho
- Data: 2024-03-15
- PO Number: PO-2024-0891

## Itens
| Item | Qty | NCM | Weight |
| --- | --- | --- | --- |
| Valve | 500 | 8481.20.90 | 250kg |
| Screw | 1000 | 7318.15.00 | 10kg |

## Totais
- Total de itens: 1500
- Peso total: 260 kg
    """
    
    print("2. Inicializando EntityExtractor...")
    extractor = EntityExtractor()
    
    print("3. Extraindo entidades para JSON estruturado via Ollama...")
    doc = extractor.extract(markdown_mock)
    
    print("\n--- JSON ESTRUTURADO (Pydantic) ---")
    print(doc.model_dump_json(indent=2))
    print("-----------------------------------\n")
    
    print("4. Executando Motor de Regras Determinísticas...")
    rules_engine = PackingListRulesEngine()
    violations = rules_engine.validate(doc)
    
    if not violations:
        print("✅ Documento validado com sucesso sem violações.")
    else:
        print("❌ Violações encontradas:")
        for v in violations:
            print(f"  - [{v.rule_id}] {v.description} (Critical: {v.is_critical})")

    assert doc.header.po_number == "PO-2024-0891", "PO Number não extraído corretamente"
    assert len(doc.items) == 2, "Quantidade de itens incorreta"
    
if __name__ == "__main__":
    test_extraction_and_rules()
