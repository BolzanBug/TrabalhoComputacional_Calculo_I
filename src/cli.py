"""
Interface de Linha de Comando (CLI) e Modo Interativo no Terminal
utilizando Rich e Readline.
"""

from __future__ import annotations

import sys
from typing import Sequence

try:
    import readline  # noqa: F401  # Habilita histórico com setas ↑/↓ no terminal Linux/WSL
except ImportError:
    pass

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.engine import LimitResult, calculate_limit, parse_function
from src.examples import DOC_EXAMPLES

console = Console()


def display_limit_result(res: LimitResult) -> None:
    """
    Exibe SOMENTE a função de entrada formatada como no papel (2D Unicode)
    e, na saída, estritamente o valor do limite.
    """
    panel = Panel(
        Text(res.pretty_input),
        title=f"[bold cyan]Função de entrada[/bold cyan] [dim]({res.limit_header})[/dim]",
        expand=False,
        border_style="cyan",
        box=box.ROUNDED,
        padding=(0, 2),
    )
    console.print(panel)
    if res.exists:
        console.print(f"[bold green]Limite:[/bold green] {res.output}\n")
    else:
        console.print(f"[bold yellow]Limite:[/bold yellow] {res.output}\n")


def _infer_default_var(raw_expr: str) -> str:
    """Sugere automaticamente 'x' (ou a única variável livre presente na expressão, ex.: 't')."""
    try:
        disp, _ = parse_function(raw_expr)
        names = sorted(sym.name for sym in disp.free_symbols)
        if "x" in names or not names:
            return "x"
        if len(names) == 1:
            return names[0]
    except Exception:
        pass
    return "x"


def show_help() -> None:
    """Mostra guia rápido de digitação de funções e pontos de limite."""
    help_text = (
        "[bold]Como digitar funções:[/bold]\n"
        "  • Potências e frações : [cyan](x^2 - 3x + 2) / (4x^2 - 7x + 3)[/cyan]\n"
        "  • Raízes              : [cyan]sqrt(x + 1)[/cyan], [cyan]cbrt(8x^3 + 2)[/cyan], [cyan]raiz(x, 4)[/cyan]\n"
        "  • Trigonométricas     : [cyan]sen(3x)[/cyan], [cyan]cos(x)[/cyan], [cyan]tg(2x)[/cyan], [cyan]sen^2(2x)[/cyan]\n"
        "  • Exponencial e Log   : [cyan]e^(6x)[/cyan], [cyan]ln(x)[/cyan], [cyan]log(x, 2)[/cyan]\n"
        "  • Módulo              : [cyan]|x - 1|[/cyan] ou [cyan]abs(x - 1)[/cyan]\n"
        "  • Por partes          : [cyan]{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }[/cyan]\n\n"
        "[bold]Como digitar o ponto do limite:[/bold]\n"
        "  • Ponto finito        : [cyan]0[/cyan], [cyan]1[/cyan], [cyan]-2[/cyan], [cyan]1/2[/cyan], [cyan]pi/4[/cyan], [cyan]e[/cyan], [cyan]a[/cyan]\n"
        "  • Limites laterais    : [cyan]2+[/cyan] (direita), [cyan]2-[/cyan] (esquerda), [cyan]0+[/cyan], [cyan]-1-[/cyan]\n"
        "  • No infinito         : [cyan]oo[/cyan] (ou [cyan]inf[/cyan]), [cyan]-oo[/cyan] (ou [cyan]-inf[/cyan]), [cyan]+-oo[/cyan] (±∞)\n\n"
        "[bold]Comandos no modo interativo:[/bold]\n"
        "  • [cyan]exemplos[/cyan]       : lista exemplos das listas da pasta [bold]docs/[/bold]\n"
        "  • [cyan]ex <N>[/cyan]         : executa o exemplo número N (ex.: [cyan]ex 3[/cyan]) ou [cyan]ex todos[/cyan]\n"
        "  • [cyan]ajuda[/cyan]          : exibe este guia\n"
        "  • [cyan]sair[/cyan]           : encerra o programa"
    )
    console.print(Panel(help_text, title="[bold]Guia Rápido[/bold]", border_style="blue", expand=False))


def show_examples_table() -> None:
    """Lista a tabela de exemplos extraídos da pasta docs/."""
    table = Table(
        title="Exemplos das Listas (pasta docs/)",
        box=box.SIMPLE_HEAVY,
        show_lines=False,
    )
    table.add_column("#", style="bold cyan", justify="right")
    table.add_column("Referência", style="dim")
    table.add_column("Função de Entrada", style="white")
    table.add_column("Tendência", style="magenta")

    for idx, ex in enumerate(DOC_EXAMPLES, start=1):
        table.add_row(str(idx), ex.id_ref, ex.expr, f"{ex.var} → {ex.point}")

    console.print(table)
    console.print("[dim]Dica: digite 'ex 1' (até 'ex 15') ou 'ex todos' para testar no modo interativo.[/dim]\n")


def run_example_by_index(idx: int) -> None:
    """Executa um exemplo específico do catálogo DOC_EXAMPLES."""
    if idx < 1 or idx > len(DOC_EXAMPLES):
        console.print(f"[red]Exemplo inválido. Escolha um número entre 1 e {len(DOC_EXAMPLES)}.[/red]\n")
        return
    ex = DOC_EXAMPLES[idx - 1]
    console.print(f"[bold magenta]▶ Exemplo #{idx}[/bold magenta] — {ex.id_ref} ({ex.categoria})")
    res = calculate_limit(ex.expr, ex.point, raw_var=ex.var)
    display_limit_result(res)


def run_all_examples() -> None:
    """Executa todos os exemplos do catálogo DOC_EXAMPLES."""
    for idx in range(1, len(DOC_EXAMPLES) + 1):
        run_example_by_index(idx)


def interactive_loop() -> int:
    """Executa o modo interativo no terminal."""
    console.print(
        Panel(
            "[bold cyan]Calculadora Simbólica de Limites[/bold cyan]\n"
            "[dim]Digite 'ajuda' para ver a sintaxe, 'exemplos' para testar itens de docs/, ou 'sair' para encerrar.[/dim]",
            box=box.ROUNDED,
            border_style="cyan",
            expand=False,
        )
    )

    while True:
        try:
            raw_expr = console.input("[bold]Função[/bold] [dim](ou comando)[/dim]: ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Encerrando calculadora.[/dim]")
            return 0

        if not raw_expr:
            continue

        cmd = raw_expr.lower()
        if cmd in ("sair", "exit", "quit", "q"):
            console.print("[dim]Encerrando calculadora.[/dim]")
            return 0
        if cmd in ("ajuda", "help", "?"):
            show_help()
            continue
        if cmd in ("exemplos", "lista"):
            show_examples_table()
            continue
        if cmd.startswith("ex "):
            arg = cmd[3:].strip()
            if arg in ("todos", "all", "*"):
                run_all_examples()
            elif arg.isdigit():
                run_example_by_index(int(arg))
            else:
                console.print("[red]Use 'ex <número>' (ex.: ex 1) ou 'ex todos'.[/red]\n")
            continue

        # Valida previamente a função para dar feedback imediato antes de pedir o ponto
        try:
            parse_function(raw_expr)
        except ValueError as err:
            console.print(f"[bold red]Erro na função:[/bold red] {err}\n")
            continue

        default_var = _infer_default_var(raw_expr)
        try:
            raw_var = console.input(f"[bold]Variável[/bold] [dim][padrão: {default_var}][/dim]: ").strip()
            if not raw_var:
                raw_var = default_var

            raw_point = console.input(
                f"[bold]{raw_var} tendendo a[/bold] [dim](ex: 0, 1, 2+, 2-, oo, -oo, +-oo)[/dim]: "
            ).strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Operação cancelada.[/dim]\n")
            continue

        try:
            res = calculate_limit(raw_expr, raw_point, raw_var=raw_var)
            console.print()
            display_limit_result(res)
        except ValueError as err:
            console.print(f"[bold red]Erro:[/bold red] {err}\n")


def print_cli_usage() -> None:
    """Imprime instruções de uso por linha de comando."""
    usage = (
        "[bold]Uso:[/bold]\n"
        "  [cyan]python3 main.py[/cyan]                                    (abre modo interativo)\n"
        "  [cyan]python3 main.py \"<função>\" <ponto> [--var x][/cyan]       (cálculo direto)\n"
        "  [cyan]python3 main.py --exemplos[/cyan]                         (roda exemplos da pasta docs/)\n"
        "  [cyan]python3 main.py --ajuda[/cyan]                            (mostra guia completo)\n\n"
        "[bold]Exemplos diretos no terminal:[/bold]\n"
        "  [cyan]python3 main.py \"(x^2 - 3x + 2)/(4x^2 - 7x + 3)\" 1[/cyan]\n"
        "  [cyan]python3 main.py \"sen(3x)/(-2x)\" 0[/cyan]\n"
        "  [cyan]python3 main.py \"x / cbrt(8x^3 + 2)\" -oo[/cyan]"
    )
    console.print(Panel(usage, title="[bold cyan]Calculadora de Limites[/bold cyan]", border_style="cyan", expand=False))


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada da aplicação CLI."""
    args = list(sys.argv[1:] if argv is None else argv)

    if not args:
        return interactive_loop()

    # Processa flags conhecidas sem confundir números negativos ('-1', '-oo') com opções
    var_name: str | None = None
    explicit_dir: str | None = None
    positional: list[str] = []

    i = 0
    while i < len(args):
        tok = args[i]
        if tok in ("-h", "--help", "--ajuda"):
            print_cli_usage()
            show_help()
            return 0
        if tok in ("-e", "--exemplos"):
            run_all_examples()
            return 0
        if tok in ("-l", "--listar-exemplos"):
            show_examples_table()
            return 0
        if tok in ("-v", "--var"):
            if i + 1 >= len(args):
                console.print("[bold red]Erro:[/bold red] informe o nome da variável após --var.")
                return 1
            var_name = args[i + 1]
            i += 2
            continue
        if tok in ("-d", "--dir"):
            if i + 1 >= len(args):
                console.print("[bold red]Erro:[/bold red] informe '+', '-' ou '+-' após --dir.")
                return 1
            explicit_dir = args[i + 1]
            i += 2
            continue
        positional.append(tok)
        i += 1

    if len(positional) != 2:
        console.print("[bold red]Erro:[/bold red] informe a função entre aspas e o ponto do limite.\n")
        print_cli_usage()
        return 1

    raw_expr, raw_point = positional
    chosen_var = var_name or _infer_default_var(raw_expr)

    try:
        res = calculate_limit(raw_expr, raw_point, raw_var=chosen_var, explicit_dir=explicit_dir)
        display_limit_result(res)
        return 0
    except ValueError as err:
        console.print(f"[bold red]Erro:[/bold red] {err}")
        return 1
