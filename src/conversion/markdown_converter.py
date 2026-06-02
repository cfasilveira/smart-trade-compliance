from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from loguru import logger
from src.llm.provider import LLMProvider

class MarkdownConverter:
    """
    Converte texto bruto (OCR ou nativo) em Markdown Semântico para facilitar
    a etapa de extração de dados JSON estruturados e aplicação de regras.
    """
    def __init__(self):
        self.llm = LLMProvider().get_model()
        self.parser = StrOutputParser()
        
        # Prompt para conversão semântica
        self.prompt = PromptTemplate.from_template(
            """Você é um especialista em logística e comércio exterior.
Sua tarefa é organizar o texto bruto extraído de um documento logístico e transformá-lo em um Markdown Semântico limpo e estruturado.

Diretrizes:
1. Identifique o TIPO DE DOCUMENTO (ex: Packing List, Fatura Comercial, Bill of Lading).
2. Extraia e organize as INFORMAÇÕES DE CABEÇALHO (Emissor, Data, PO, Referência, Incoterm, etc).
3. Transforme as listas ou tabelas de itens em FORMATO DE TABELA MARKDOWN válida.
4. Extraia os TOTAIS do documento.
5. NÃO invente dados. Se algo não estiver no texto, omita.
6. Mantenha os números, NCMs, pesos e quantidades EXATAMENTE como estão no texto.

TEXTO BRUTO:
{raw_text}

MARKDOWN SEMÂNTICO:"""
        )
        self.chain = self.prompt | self.llm | self.parser

    def convert(self, raw_text: str) -> str:
        logger.info("Converting raw text to Semantic Markdown using LLM...")
        try:
            markdown_content = self.chain.invoke({"raw_text": raw_text})
            logger.debug("Successfully converted to Semantic Markdown.")
            return markdown_content
        except Exception as e:
            logger.error(f"Failed to convert to Markdown: {e}")
            raise
