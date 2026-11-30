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
    Exibe SOMENTE a função de entrada formatada como no papel (2D Unicode),
    sem quebrar linhas no meio da fórmula, e na saída estritamente o valor do limite.
    """
    lines = res.pretty_input.splitlines() or [res.pretty_input]
    max_width = max(len(line) for line in lines)

    # Se a fórmula 2D couber na largura atual do terminal, exibe dentro da caixa arredondada;
    # se for mais larga que a janela, imprime sem caixa para nunca cortar nem embaralhar barras de fração/raiz.
    if max_width + 8 <= console.width:
        panel = Panel(
            Text(res.pretty_input, no_wrap=True),
            title=f"[bold cyan]Função de entrada[/bold cyan] [dim]({res.limit_header})[/dim]",
            expand=False,
            border_style="cyan",
            box=box.ROUNDED,
            padding=(0, 2),
        )
        console.print(panel)
    else:
        console.print(f"[bold cyan]── Função de entrada[/bold cyan] [dim]({res.limit_header})[/dim] [bold cyan]──[/bold cyan]")
        console.print(Text(res.pretty_input, no_wrap=True), soft_wrap=True, crop=False)
        console.print("[bold cyan]" + "─" * min(console.width, max_width + 2) + "[/bold cyan]")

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
    """Mostra um guia completo com todos os casos únicos de funções e pontos de limite."""
    fn_table = Table(
        title="1) Guia Completo de Funções — Todos os Casos Únicos",
        box=box.ROUNDED,
        border_style="cyan",
        show_lines=True,
    )
    fn_table.add_column("Caso Único", style="bold white", no_wrap=True)
    fn_table.add_column("Como Digitar", style="cyan")
    fn_table.add_column("Observação Importante", style="dim")

    fn_rows = [
        (
            "Polinômios / Multiplicação",
            "3x^3 - 5x^2 + 2x - 1",
            "Aceita ^ ou ** para potência; não precisa digitar * em 3x ou 2(x+1).",
        ),
        (
            "Fração simples (REGRA DE OURO)",
            "(x^2 - 3x + 2) / (4x^2 - 7x + 3)",
            "Sempre envolva numerador e denominador compostos em (...) ou [...].",
        ),
        (
            "Fração dentro de fração",
            "(1/(x + 2) - 1/2) / x",
            "Frações compostas aninhadas são exibidas em 2D como no papel.",
        ),
        (
            "Produto fatorado / Colchetes",
            "[(x + 3)^2 - 16] / [(x - 1)(x + 1)]",
            "Colchetes [...] funcionam como parênteses externos.",
        ),
        (
            "Expoente negativo / fracionário",
            "x^(-2/3) + (1/2)^(x - 2)",
            "Coloque expoentes negativos ou em fração entre parênteses: ^(-2/3).",
        ),
        (
            "Raiz quadrada",
            "sqrt(x + 1)   ou   raiz(x + 1)",
            "Também aceita símbolo √(x + 1) colado de PDF/Word.",
        ),
        (
            "Raiz cúbica (real em ℝ)",
            "cbrt(8x^3 + 2)   ou   raiz3(8x^3 + 2)",
            "Calcula a raiz cúbica real mesmo para valores negativos (x → -∞).",
        ),
        (
            "Raiz de índice n (4ª, 5ª...)",
            "raiz(x^4 - 3, 4)   ou   root(x^4 - 3, 4)",
            "O segundo argumento após a vírgula indica o índice da raiz.",
        ),
        (
            "Raízes aninhadas",
            "sqrt(x + sqrt(x + sqrt(x)))",
            "Pode colocar raízes dentro de raízes livremente.",
        ),
        (
            "Trigonométricas (PT ou EN)",
            "sen(3x), cos(2x), tg(x), cotg(x), sec(x), cossec(x)",
            "Aceita português (sen, tg, cotg, cossec) ou inglês (sin, tan, cot, csc).",
        ),
        (
            "Potência trigonométrica",
            "sen^2(2x)   ou   x * tg^2(4x) + sen^3(x)",
            "Suporta o expoente direto no nome da função como escrito no papel.",
        ),
        (
            "Trigonométricas inversas",
            "arcsen(x), arccos(x), arctg(x)",
            "Também aceita asin(x), acos(x), atan(x).",
        ),
        (
            "Número de Euler (e) e Pi (π)",
            "(e^(6x) - 1)/x   e   cos(pi * x)",
            "'e' é a constante de Euler (2,718...) e 'pi' (ou π) é 3,1415...",
        ),
        (
            "Logaritmo natural e outras bases",
            "ln(x),  log_2(x - 2),  log_{1/2}(x),  log10(x)",
            "'ln(x)' é base e; 'log_b(...)' ou 'log(x, b)' usa base b qualquer.",
        ),
        (
            "Módulo (valor absoluto)",
            "|x^2 - 3x - 4|   ou   abs(x^2 - 3x - 4)",
            "Funciona com barras |...| (inclusive múltiplos módulos na mesma conta).",
        ),
        (
            "Maior inteiro / Piso (⌊x⌋)",
            "[[x]] * x + 1   ou   floor(x) * x + 1",
            "Duplo colchete [[x]] das listas do Prof. Tosini vira piso ⌊x⌋.",
        ),
        (
            "Função definida por partes { }",
            "{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }",
            "Separe cada ramo com ';' e a condição com ', se ...' (aceita <=, >=, !=).",
        ),
        (
            "Parâmetros constantes (a, b, n)",
            "(x^n - a^n) / (x - a)    ou   sen(a*x)/sen(b*x)",
            "Outras letras além da variável do limite são tratadas como constantes reais.",
        ),
        (
            "Outras variáveis (t, p, h)",
            "(t^2 - 64) / (t - 8)",
            "Se a função só tiver 't', o programa sugere a variável 't' sozinho.",
        ),
    ]
    for caso, digitar, obs in fn_rows:
        fn_table.add_row(caso, digitar, obs)

    pt_table = Table(
        title="2) Guia de Pontos de Tendência (Para Onde a Variável Tende)",
        box=box.ROUNDED,
        border_style="magenta",
        show_lines=False,
    )
    pt_table.add_column("Tipo de Limite", style="bold white", no_wrap=True)
    pt_table.add_column("Como Digitar o Ponto", style="magenta")
    pt_table.add_column("Significado", style="dim")

    pt_rows = [
        ("Ponto finito comum", "0,  1,  -2,  1/2,  -3/2", "Limite bilateral (verifica direita e esquerda)."),
        ("Constante / Parâmetro", "pi,  pi/4,  -pi/6,  e,  a", "Tende a π, fração de π, número e ou parâmetro a."),
        ("Lateral pela direita (+)", "2+,  0+,  -1+,  (pi/2)+", "x se aproxima por valores maiores que o ponto."),
        ("Lateral pela esquerda (-)", "2-,  0-,  -1-,  (pi/2)-", "x se aproxima por valores menores que o ponto."),
        ("Mais infinito (+∞)", "oo   ou   +oo   ou   inf", "Variável cresce ilimitadamente (x → +∞)."),
        ("Menos infinito (-∞)", "-oo   ou   -inf", "Variável decresce ilimitadamente (x → -∞)."),
        ("Mais ou menos infinito (±∞)", "+-oo   ou   +-inf", "Calcula +∞ e -∞ juntos (como nas seções 6, 7 e 8)."),
    ]
    for tipo, digitar, sig in pt_rows:
        pt_table.add_row(tipo, digitar, sig)

    console.print()
    console.print(fn_table)
    console.print()
    console.print(pt_table)
    console.print(
        "\n[bold]Comandos no modo interativo:[/bold] "
        "[cyan]guia[/cyan] (ou [cyan]ajuda[/cyan]) • "
        "[cyan]exemplos[/cyan] • "
        "[cyan]ex 1[/cyan]..[cyan]ex 15[/cyan] • "
        "[cyan]ex todos[/cyan] • "
        "[cyan]sair[/cyan]\n"
    )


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
            "• Digite [bold cyan]guia[/bold cyan] para ver [bold]todos os casos únicos[/bold] de como escrever funções e limites.\n"
            "• Digite [bold cyan]exemplos[/bold cyan] (ou [bold cyan]ex 1[/bold cyan]..[bold cyan]ex 15[/bold cyan]) para testar exercícios da pasta [bold]docs/[/bold].\n"
            "• Digite [bold cyan]sair[/bold cyan] para encerrar.",
            box=box.ROUNDED,
            border_style="cyan",
            expand=False,
        )
    )

    while True:
        try:
            raw_expr = console.input("[bold]Função[/bold] [dim](ou 'guia' / 'exemplos' / 'sair')[/dim]: ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Encerrando calculadora.[/dim]")
            return 0

        if not raw_expr:
            continue

        cmd = raw_expr.lower()
        if cmd in ("sair", "exit", "quit", "q"):
            console.print("[dim]Encerrando calculadora.[/dim]")
            return 0
        if cmd in ("guia", "ajuda", "help", "?"):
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

        try:
            parse_function(raw_expr)
        except ValueError as err:
            console.print(f"[bold red]Erro na função:[/bold red] {err}")
            console.print("[dim]Dica: digite 'guia' para ver exemplos de todos os formatos aceitos.[/dim]\n")
            continue

        default_var = _infer_default_var(raw_expr)
        try:
            raw_var = console.input(f"[bold]Variável[/bold] [dim]\\[padrão: {default_var}][/dim]: ").strip()
            if not raw_var:
                raw_var = default_var

            raw_point = console.input(
                f"[bold]{raw_var} tendendo a[/bold] [dim](ex: 0, 1, 2+, 2-, pi/4, oo, -oo, +-oo)[/dim]: "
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
        "  [cyan]./run.sh[/cyan]                                         (abre modo interativo)\n"
        "  [cyan]./run.sh --guia[/cyan]                                  (mostra guia completo com todos os casos únicos)\n"
        "  [cyan]./run.sh --exemplos[/cyan]                              (roda exemplos da pasta docs/)\n"
        "  [cyan]./run.sh \"<função>\" <ponto> [--var x][/cyan]            (cálculo direto)\n\n"
        "[bold]Exemplos diretos no terminal:[/bold]\n"
        "  [cyan]./run.sh \"(x^2 - 3x + 2)/(4x^2 - 7x + 3)\" 1[/cyan]\n"
        "  [cyan]./run.sh \"sen(3x)/(-2x)\" 0[/cyan]\n"
        "  [cyan]./run.sh \"x / cbrt(8x^3 + 2)\" -oo[/cyan]"
    )
    console.print(Panel(usage, title="[bold cyan]Calculadora de Limites[/bold cyan]", border_style="cyan", expand=False))


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada da aplicação CLI."""
    args = list(sys.argv[1:] if argv is None else argv)

    if not args:
        return interactive_loop()

    var_name: str | None = None
    explicit_dir: str | None = None
    positional: list[str] = []

    i = 0
    while i < len(args):
        tok = args[i]
        if tok in ("-h", "--help", "--ajuda", "-g", "--guia"):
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
