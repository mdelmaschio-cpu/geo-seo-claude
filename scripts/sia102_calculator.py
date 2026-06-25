#!/usr/bin/env python3
"""
Calcolatore onorari architetto — Norma SIA 102:2014
Swiss Society of Engineers and Architects (SIA) architect fee calculator.

Formula base: H = n(Bk) × z × Bk
  Bk = costi di costruzione BKP 2 (CHF)
  n  = aliquota normalizzata dalla curva SIA 102 (%)
  z  = fattore di difficoltà
  H  = onorario totale (CHF)
"""

import math
import argparse
from dataclasses import dataclass, field
from typing import Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import box

    _RICH = True
except ImportError:
    _RICH = False

# ---------------------------------------------------------------------------
# SIA 102:2014 — Tabella aliquote normalizzate (curva logaritmica, Edifici HB)
# Fonte: SIA 102:2014, Diagramma 2
# ---------------------------------------------------------------------------
_RATE_TABLE: list[tuple[float, float]] = [
    (50_000,        18.0),
    (100_000,       15.0),
    (200_000,       12.5),
    (500_000,       10.0),
    (1_000_000,      8.5),
    (2_000_000,      7.5),
    (5_000_000,      6.5),
    (10_000_000,     5.8),
    (20_000_000,     5.2),
    (50_000_000,     4.5),
    (100_000_000,    4.0),
    (200_000_000,    3.7),
]

# ---------------------------------------------------------------------------
# Categorie di difficoltà (fattore z) — SIA 102:2014, Art. 4.4
# ---------------------------------------------------------------------------
DIFFICULTY: dict[int, tuple[str, float, str]] = {
    1: ("Molto semplice",   0.70, "Costruzioni semplici e fortemente standardizzate"),
    2: ("Semplice",         0.85, "Costruzioni di tipo corrente con bassa complessità"),
    3: ("Normale",          1.00, "Costruzioni di complessità media (valore di riferimento)"),
    4: ("Complessa",        1.15, "Costruzioni con elementi di complessità elevata"),
    5: ("Molto complessa",  1.30, "Costruzioni tecnicamente o formalmente complesse"),
    6: ("Speciale",         1.50, "Costruzioni uniche, restauro monumentale, high-tech"),
}

# ---------------------------------------------------------------------------
# Fasi delle prestazioni di base — SIA 102:2014, Tabella 2 (Architetto)
# Percentuale dell'onorario totale per fase
# ---------------------------------------------------------------------------
PHASES: list[tuple[str, str, int]] = [
    ("21", "Studi preliminari",                   3),
    ("31", "Progetto di massima (Vorprojekt)",    15),
    ("32", "Progetto definitivo (Bauprojekt)",    20),
    ("33", "Procedure autorizzative",              5),
    ("41", "Bando d'appalto (Ausschreibung)",      8),
    ("51", "Progetto esecutivo",                  15),
    ("52", "Direzione lavori (Ausführung)",        30),
    ("53", "Collaudo e messa in servizio",          4),
]
assert sum(p[2] for p in PHASES) == 100, "Le percentuali delle fasi devono sommare a 100"


# ---------------------------------------------------------------------------
# Logica di calcolo
# ---------------------------------------------------------------------------

def _interpolate_n(bk: float) -> float:
    """Calcola l'aliquota normalizzata n(%) per un dato Bk (interpolazione logaritmica)."""
    if bk <= _RATE_TABLE[0][0]:
        return _RATE_TABLE[0][1]
    if bk >= _RATE_TABLE[-1][0]:
        return _RATE_TABLE[-1][1]
    for i in range(len(_RATE_TABLE) - 1):
        bk_lo, n_lo = _RATE_TABLE[i]
        bk_hi, n_hi = _RATE_TABLE[i + 1]
        if bk_lo <= bk <= bk_hi:
            t = (math.log10(bk) - math.log10(bk_lo)) / (math.log10(bk_hi) - math.log10(bk_lo))
            return n_lo + t * (n_hi - n_lo)
    return _RATE_TABLE[-1][1]


@dataclass
class PhaseResult:
    code: str
    name: str
    percentage: int
    fee: float


@dataclass
class SIA102Result:
    bk: float
    n_pct: float
    z: float
    difficulty_label: str
    base_fee: float            # n × Bk  (senza fattore difficoltà)
    total_fee: float           # n × z × Bk
    phases: list[PhaseResult] = field(default_factory=list)
    selected_pct: int = 100   # somma % fasi selezionate


def calculate(
    bk: float,
    difficulty: int = 3,
    selected_phases: Optional[list[str]] = None,
) -> SIA102Result:
    """
    Calcola l'onorario dell'architetto secondo SIA 102:2014.

    Args:
        bk: Costi di costruzione BKP 2 in CHF.
        difficulty: Categoria di difficoltà da 1 (molto semplice) a 6 (speciale).
        selected_phases: Codici delle fasi da includere; None = tutte.

    Returns:
        SIA102Result con il dettaglio del calcolo.
    """
    if bk <= 0:
        raise ValueError("I costi di costruzione Bk devono essere > 0")
    if difficulty not in DIFFICULTY:
        raise ValueError(f"La difficoltà deve essere tra 1 e 6, ricevuto: {difficulty}")

    label, z, _ = DIFFICULTY[difficulty]
    n = _interpolate_n(bk)
    base_fee = n / 100.0 * bk
    total_fee = base_fee * z

    if selected_phases is None:
        selected_phases = [p[0] for p in PHASES]

    selected_pct = sum(p[2] for p in PHASES if p[0] in selected_phases)

    phase_results = [
        PhaseResult(
            code=code,
            name=name,
            percentage=pct,
            fee=total_fee * pct / 100.0,
        )
        for code, name, pct in PHASES
        if code in selected_phases
    ]

    return SIA102Result(
        bk=bk,
        n_pct=n,
        z=z,
        difficulty_label=label,
        base_fee=base_fee,
        total_fee=total_fee,
        phases=phase_results,
        selected_pct=selected_pct,
    )


# ---------------------------------------------------------------------------
# Formattazione output
# ---------------------------------------------------------------------------

def _chf(amount: float) -> str:
    """Formatta un importo in CHF con separatore migliaia svizzero (apostrofo)."""
    return "CHF {:,.0f}".format(amount).replace(",", "'")


def print_report(result: SIA102Result) -> None:
    """Stampa il report del calcolo onorari."""
    if _RICH:
        _print_rich(result)
    else:
        _print_plain(result)


def _print_plain(r: SIA102Result) -> None:
    sep = "=" * 62
    print(sep)
    print("  ONORARI ARCHITETTO — SIA 102:2014")
    print(sep)
    print(f"  Costi di costruzione BKP 2 (Bk) : {_chf(r.bk)}")
    print(f"  Aliquota normalizzata n(Bk)      : {r.n_pct:.2f}%")
    print(f"  Categoria di difficoltà          : {r.difficulty_label} (z = {r.z:.2f})")
    print(f"  Onorario base  n × Bk            : {_chf(r.base_fee)}")
    print(f"  Onorario totale  n × z × Bk      : {_chf(r.total_fee)}")
    print()
    print("  Ripartizione per fasi (SIA 102:2014, Tabella 2)")
    print("-" * 62)
    print(f"  {'Fase':<5} {'Descrizione':<38} {'%':>4}  {'Onorario':>14}")
    print("-" * 62)
    for p in r.phases:
        print(f"  {p.code:<5} {p.name:<38} {p.percentage:>3}%  {_chf(p.fee):>14}")
    print("-" * 62)
    partial = sum(p.fee for p in r.phases)
    print(f"  {'Totale fasi selezionate':<44} {r.selected_pct:>3}%  {_chf(partial):>14}")
    print(sep)


def _print_rich(r: SIA102Result) -> None:
    console = Console()

    header = Panel(
        f"[bold]ONORARI ARCHITETTO[/bold] — Norma SIA 102:2014\n\n"
        f"[cyan]Costi di costruzione BKP 2 (Bk):[/cyan]  [bold]{_chf(r.bk)}[/bold]\n"
        f"[cyan]Aliquota normalizzata n(Bk):[/cyan]      [bold]{r.n_pct:.2f}%[/bold]\n"
        f"[cyan]Categoria di difficoltà:[/cyan]          [bold]{r.difficulty_label}[/bold]  (z = {r.z:.2f})\n\n"
        f"[cyan]Onorario base  (n × Bk):[/cyan]         {_chf(r.base_fee)}\n"
        f"[green bold]Onorario totale (n × z × Bk):[/green bold]  [green bold]{_chf(r.total_fee)}[/green bold]",
        title="[bold blue]SIA 102:2014[/bold blue]",
        expand=False,
        box=box.ROUNDED,
    )
    console.print(header)

    table = Table(
        title="Ripartizione per fasi — SIA 102:2014, Tabella 2",
        box=box.SIMPLE_HEAD,
        show_footer=True,
    )
    table.add_column("Fase",        style="bold", footer="Totale")
    table.add_column("Descrizione", footer="")
    table.add_column("%",           justify="right", footer=str(r.selected_pct) + "%")
    table.add_column("Onorario",    justify="right",
                     footer=f"[bold green]{_chf(sum(p.fee for p in r.phases))}[/bold green]")

    for p in r.phases:
        table.add_row(p.code, p.name, f"{p.percentage}%", _chf(p.fee))

    console.print(table)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sia102_calculator",
        description="Calcolo onorari architetto secondo norma SIA 102:2014 (Svizzera)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Categorie di difficoltà (z):
  1 = Molto semplice (z=0.70)  — costruzioni standardizzate
  2 = Semplice       (z=0.85)  — bassa complessità
  3 = Normale        (z=1.00)  — complessità media (riferimento)
  4 = Complessa      (z=1.15)  — elementi di complessità elevata
  5 = Molto complessa(z=1.30)  — alta complessità tecnica/formale
  6 = Speciale       (z=1.50)  — restauro monumentale, high-tech

Fasi disponibili: 21 31 32 33 41 51 52 53

Esempi:
  python sia102_calculator.py 2500000
  python sia102_calculator.py 5000000 --difficulty 4
  python sia102_calculator.py 1200000 --difficulty 3 --phases 31 32 33 51 52
        """,
    )
    parser.add_argument(
        "bk",
        type=float,
        metavar="BK",
        help="Costi di costruzione BKP 2 in CHF (es. 2500000)",
    )
    parser.add_argument(
        "--difficulty", "-d",
        type=int,
        default=3,
        choices=range(1, 7),
        metavar="1-6",
        help="Categoria di difficoltà 1-6 (default: 3 = Normale)",
    )
    parser.add_argument(
        "--phases", "-p",
        nargs="+",
        choices=["21", "31", "32", "33", "41", "51", "52", "53"],
        metavar="FASE",
        help="Fasi da includere (default: tutte)",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    result = calculate(args.bk, args.difficulty, args.phases)
    print_report(result)


if __name__ == "__main__":
    main()
