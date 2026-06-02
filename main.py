import typer
from pathlib import Path
from loguru import logger
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from datetime import datetime
import concurrent.futures

from src.pipeline import CompliancePipeline

app = typer.Typer(help="Smart Trade Compliance - Intelligent Document Quality Assurance")
console = Console()

def render_summary_table(results: list):
    """Renderiza uma tabela rica com o resumo do processamento em lote."""
    table = Table(title="[bold blue]Resultados da Auditoria Logística[/bold blue]", show_header=True, header_style="bold magenta")
    
    table.add_column("Arquivo", style="dim", width=35)
    table.add_column("Referência (PO)", justify="center")
    table.add_column("Status", justify="center", style="bold")
    table.add_column("Regras Acionadas", style="yellow")
    table.add_column("Data Avaliação", justify="center")

    approved_count = 0
    rejected_count = 0
    
    for r in results:
        if not r["success"]:
            table.add_row(r["filename"], "-", "[red]FALHA[/red]", f"[red]{r['error']}[/red]", "-")
            continue
            
        status_color = "[green]APPROVED[/green]" if r["status"] == "APPROVED" else "[red]REJECTED[/red]"
        
        if r["status"] == "APPROVED":
            approved_count += 1
        else:
            rejected_count += 1
            
        rules_triggered = "; ".join([v.rule_id for v in r["violations"]]) if r["violations"] else "-"
        current_date = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        table.add_row(
            r["filename"],
            r["po_number"],
            status_color,
            rules_triggered,
            current_date
        )

    console.print()
    console.print(table)
    
@app.command()
def process(
    input_path: Path = typer.Argument(..., help="Caminho para o PDF ou pasta contendo PDFs"),
):
    """
    Processa documentos logísticos aplicando extração LLM e motor de regras.
    """
    pipeline = CompliancePipeline()
    results = []
    
    if input_path.is_file():
        rprint(f"[bold blue]Processando arquivo único:[/bold blue] {input_path.name}")
        result = pipeline.process_document(input_path)
        results.append(result)
        
    elif input_path.is_dir():
        rprint(f"[bold blue]Processando pasta em lote:[/bold blue] {input_path}")
        pdf_files = list(input_path.glob("*.pdf"))
        
        if not pdf_files:
            rprint("[yellow]Nenhum arquivo PDF encontrado na pasta.[/yellow]")
            raise typer.Exit()
            
        rprint(f"[dim]Iniciando processamento paralelo para {len(pdf_files)} arquivos...[/dim]")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_pdf = {executor.submit(pipeline.process_document, pdf): pdf for pdf in pdf_files}
            for future in concurrent.futures.as_completed(future_to_pdf):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as exc:
                    pdf = future_to_pdf[future]
                    logger.error(f"{pdf.name} gerou uma exceção durante o processamento: {exc}")
    else:
        logger.error(f"Caminho inválido: {input_path}")
        raise typer.Exit(code=1)
        
    # Renderizar a tabela no final
    render_summary_table(results)

if __name__ == "__main__":
    # Ajustando o nível de log para evitar verbosidade excessiva da Loguru na tabela final
    import sys
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    app()
