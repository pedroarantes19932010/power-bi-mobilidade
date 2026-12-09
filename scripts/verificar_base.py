"""Valida o contrato da base e recalcula os KPIs sem Power BI Desktop."""

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

COLUNAS = (
    "data", "aplicativo", "turno", "horas_online", "km_total",
    "receita", "combustivel", "outros_custos",
)
DIAS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
TURNOS = ("Tarde", "Noite", "Madrugada")
APLICATIVOS = ("Uber", "99")
RAIZ = Path(__file__).resolve().parents[1]


def carregar(origem):
    leitor = csv.DictReader(origem, delimiter=";", strict=True)
    cabecalho = leitor.fieldnames or []
    faltantes = [nome for nome in COLUNAS if nome not in cabecalho]
    if faltantes:
        raise ValueError("colunas ausentes: " + ", ".join(faltantes))
    if len(set(cabecalho)) != len(cabecalho):
        raise ValueError("cabeçalho com colunas repetidas")
    registros = []
    for numero, linha in enumerate(leitor, 1):
        try:
            if None in linha or any(linha[nome] is None for nome in COLUNAS):
                raise ValueError("quantidade incorreta de campos")
            dia = date.fromisoformat(linha["data"].strip())
            aplicativo, turno = (linha[nome].strip() for nome in COLUNAS[1:3])
            if aplicativo not in APLICATIVOS or turno not in TURNOS:
                raise ValueError("aplicativo ou turno desconhecido")
            valores = tuple(Decimal(linha[nome]) for nome in COLUNAS[3:])
            if not all(valor.is_finite() for valor in valores):
                raise ValueError("valores não finitos")
            if valores[0] <= 0 or valores[1] < 0:
                raise ValueError("horas devem ser positivas e distância não negativa")
        except (ValueError, InvalidOperation) as erro:
            raise ValueError(f"registro {numero}: {erro}") from erro
        registros.append((dia, aplicativo, turno, *valores))
    if not registros:
        raise ValueError("CSV sem turnos")
    return registros


def resumir(registros):
    horas, km, receita, combustivel, outros = (
        sum((registro[campo] for registro in registros), Decimal(0))
        for campo in range(3, 8)
    )
    custo = combustivel + outros
    resultado = receita - custo
    por_hora = resultado / horas if horas else None
    return len(registros), horas, km, receita, custo, resultado, por_hora


def br(valor):
    if valor is None:
        return "—"
    return f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tabelas(registros):
    grupos = [("Total", registros)]
    grupos.extend((app, [r for r in registros if r[1] == app]) for app in APLICATIVOS)
    totais = []
    for nome, grupo in grupos:
        qtd, *valores = resumir(grupo)
        totais.append("| " + " | ".join((nome, str(qtd), *(br(v) for v in valores))) + " |")

    matriz = []
    for indice, dia in enumerate(DIAS):
        celulas = [dia]
        for turno in TURNOS:
            grupo = [r for r in registros if r[0].weekday() == indice and r[2] == turno]
            resumo = resumir(grupo)
            celulas.append(f"{br(resumo[-1])} ({resumo[0]})")
        matriz.append("| " + " | ".join(celulas) + " |")
    return totais, matriz


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=RAIZ / "data/turnos-demonstracao.csv")
    parser.add_argument("--conferir-readme", action="store_true")
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as origem:
            totais, matriz = tabelas(carregar(origem))
        if args.conferir_readme:
            readme = (RAIZ / "README.md").read_text(encoding="utf-8")
            for grupo in (totais, matriz):
                if "\n".join(grupo) not in readme:
                    raise ValueError("tabela calculada diverge do README")
    except (OSError, ValueError, csv.Error) as erro:
        parser.exit(1, f"Erro: {erro}\n")
    print("\n".join(totais + [""] + matriz))


if __name__ == "__main__":
    main()
