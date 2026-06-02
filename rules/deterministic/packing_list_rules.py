from typing import List
from dataclasses import dataclass
from src.output.schemas.compliance_result import PackingListDocument

@dataclass
class RuleViolation:
    rule_id: str
    description: str
    is_critical: bool

class PackingListRulesEngine:
    """
    Camada determinística de validação de regras de negócio.
    Esta classe opera sobre o schema Pydantic JSON validado, não sobre texto livre.
    """
    
    def validate(self, doc: PackingListDocument) -> List[RuleViolation]:
        violations = []
        
        # Rule 1: Validação de NCM
        for i, item in enumerate(doc.items):
            if item.ncm:
                # NCM brasileiro/mercosul deve ter 8 dígitos (pode conter pontos)
                digits_only = "".join(filter(str.isdigit, item.ncm))
                if len(digits_only) != 8:
                    violations.append(
                        RuleViolation(
                            rule_id="DET-001",
                            description=f"Item '{item.description}': NCM '{item.ncm}' inválido. Deve ter exatamente 8 dígitos.",
                            is_critical=True
                        )
                    )
            else:
                violations.append(
                    RuleViolation(
                        rule_id="DET-002",
                        description=f"Item '{item.description}': NCM não informado.",
                        is_critical=True
                    )
                )

        # Rule 2: Consistência de Peso
        if doc.total_weight_kg is not None:
            calculated_weight = sum((i.weight_kg or 0.0) for i in doc.items)
            # Se a divergência for maior que 2% do total declarado
            if calculated_weight > 0:
                deviation = abs(calculated_weight - doc.total_weight_kg) / doc.total_weight_kg
                if deviation > 0.02:
                    violations.append(
                        RuleViolation(
                            rule_id="DET-003",
                            description=f"Divergência de peso: Declarado {doc.total_weight_kg}kg, Calculado dos itens {calculated_weight}kg.",
                            is_critical=True
                        )
                    )
                    
        return violations
