from loguru import logger
from langchain_core.prompts import PromptTemplate
from src.llm.provider import LLMProvider
from src.output.schemas.compliance_result import PackingListDocument

class EntityExtractor:
    """
    Usa LangChain com structured output para extrair entidades do Markdown Semântico
    (gerado algoritmicamente pelo Python) e popular um schema Pydantic rigidamente tipado.
    A LLM é chamada apenas UMA vez (Single-Pass).
    """
    def __init__(self):
        self.llm = LLMProvider().get_model()
        
        # O Mistral-Nemo suporta tool calling / structured output no LangChain >= 0.3
        self.structured_llm = self.llm.with_structured_output(PackingListDocument)
        
        self.prompt = PromptTemplate.from_template(
            """Você é um extrator de dados logísticos preciso.
Extraia as informações do documento abaixo (formatado em Markdown Semântico) e preencha o schema JSON solicitado.
O documento é um Packing List (romaneio).

Diretrizes:
- Se uma informação não estiver presente, retorne null/None, não invente valores.
- Para NCMs, mantenha a formatação original (ex: 8481.20.90).
- Para pesos e quantidades numéricas, extraia apenas o valor numérico (sem unidades).
- Preste atenção especial nas tabelas Markdown — cada linha da tabela é um item do romaneio.

DOCUMENTO:
{semantic_markdown}
"""
        )
        self.chain = self.prompt | self.structured_llm

    def extract(self, semantic_markdown: str) -> PackingListDocument:
        logger.info("Extracting structured entities from Semantic Markdown (Single-Pass)...")
        try:
            result = self.chain.invoke({"semantic_markdown": semantic_markdown})
            logger.debug("Entities successfully extracted into Pydantic schema.")
            return result
        except Exception as e:
            logger.error(f"Failed to extract entities: {e}")
            raise
