from pydantic import BaseModel, Field
from typing import List, Optional

class PackingListItem(BaseModel):
    description: str = Field(description="Descrição do item ou produto")
    qty: float = Field(description="Quantidade do item")
    ncm: str = Field(description="Código NCM (Nomenclatura Comum do Mercosul)")
    weight_kg: Optional[float] = Field(None, description="Peso do item em KG (apenas números)")
    
class PackingListHeader(BaseModel):
    issuer: Optional[str] = Field(None, description="Emissor do documento (empresa)")
    date: Optional[str] = Field(None, description="Data de emissão no formato YYYY-MM-DD")
    po_number: Optional[str] = Field(None, description="Número do Purchase Order (PO) ou Referência")

class PackingListDocument(BaseModel):
    header: PackingListHeader
    items: List[PackingListItem] = Field(description="Lista de itens declarados na tabela")
    total_weight_kg: Optional[float] = Field(None, description="Peso total declarado")
    total_qty: Optional[float] = Field(None, description="Quantidade total de itens declarada")
