"""Núcleo do ARA 130 Hábitos de Estudo.

Rotina semanal (carga por matéria e por dia, conflitos de horário),
revisões espaçadas (+1, +3, +7, +14, +30 dias) e constância
(sequências e grade das últimas 5 semanas). Só biblioteca padrão,
tudo determinístico a partir das datas informadas.
"""
from __future__ import annotations

import json
from datetime import date, timedelta

DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
DIAS_NOME = {
    "seg": "segunda", "ter": "terça", "qua": "quarta", "qui": "quinta",
    "sex": "sexta", "sab": "sábado", "dom": "domingo",
}
INTERVALOS_REVISAO = [1, 3, 7, 14, 30]
DATA_REFERENCIA = date(2026, 12, 16)


class ErroEstudo(ValueError):
    pass


def _minutos(horario: str) -> int:
    try:
        h, m = horario.split(":")
        h, m = int(h), int(m)
    except (ValueError, AttributeError):
        raise ErroEstudo(f'horário inválido: {horario!r} (esperado "HH:MM")')
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ErroEstudo(f"horário fora do dia: {horario!r}")
    return h * 60 + m


def validar_blocos(dados) -> list[dict]:
    bruto = dados.get("blocos") if isinstance(dados, dict) else dados
    if not isinstance(bruto, list) or not bruto:
        raise ErroEstudo('esperado {"blocos": [...]} com ao menos um bloco')
    blocos = []
    for i, item in enumerate(bruto, 1):
        if not isinstance(item, dict):
            raise ErroEstudo(f"bloco {i}: precisa ser um objeto")
        dia = str(item.get("dia", "")).strip().lower()
        if dia not in DIAS:
            raise ErroEstudo(f"bloco {i}: dia inválido {dia!r} (use seg..dom)")
        materia = str(item.get("materia", "")).strip()
        if not materia:
            raise ErroEstudo(f"bloco {i}: matéria vazia")
        inicio = str(item.get("inicio", "")).strip()
        inicio_min = _minutos(inicio)
        duracao = item.get("duracaoMin")
        if not isinstance(duracao, (int, float)) or not (5 <= duracao <= 12 * 60):
            raise ErroEstudo(f"bloco {i}: duracaoMin precisa ficar entre 5 e 720")
        if inicio_min + duracao > 24 * 60:
            raise ErroEstudo(f"bloco {i}: termina depois da meia-noite")
        blocos.append({
            "dia": dia, "materia": materia, "inicio": inicio,
            "inicioMin": inicio_min, "duracaoMin": int(duracao),
            "fimMin": inicio_min + int(duracao),
        })
    blocos.sort(key=lambda b: (DIAS.index(b["dia"]), b["inicioMin"], b["materia"]))
    return blocos


def _data(valor, padrao: date) -> date:
    if valor is None:
        return padrao
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroEstudo(f"data inválida: {valor!r} (esperado AAAA-MM-DD)")


def analisar_rotina(blocos: list[dict], data_inicio: date) -> dict:
    """data_inicio é a segunda-feira da semana da rotina."""
    if data_inicio.weekday() != 0:
        # Recua até a segunda da mesma semana, sem surpreender.
        data_inicio = data_inicio - timedelta(days=data_inicio.weekday())
    carga_materia: dict[str, int] = {}
    carga_dia: dict[str, int] = {d: 0 for d in DIAS}
    for b in blocos:
        carga_materia[b["materia"]] = carga_materia.get(b["materia"], 0) + b["duracaoMin"]
        carga_dia[b["dia"]] += b["duracaoMin"]
    conflitos = []
    for i, a in enumerate(blocos):
        for b in blocos[i + 1:]:
            if a["dia"] == b["dia"] and a["inicioMin"] < b["fimMin"] and b["inicioMin"] < a["fimMin"]:
                conflitos.append({
                    "dia": a["dia"],
                    "descricao": f"{a['materia']} ({a['inicio']}) × {b['materia']} ({b['inicio']})",
                })
    # Primeira vez que cada matéria aparece na semana -> revisões.
    primeira: dict[str, date] = {}
    for b in blocos:
        quando = data_inicio + timedelta(days=DIAS.index(b["dia"]))
        if b["materia"] not in primeira or quando < primeira[b["materia"]]:
            primeira[b["materia"]] = quando
    revisoes = []
    for materia in sorted(primeira):
        base = primeira[materia]
        for dias in INTERVALOS_REVISAO:
            revisoes.append({
                "materia": materia,
                "estudo": base.isoformat(),
                "revisao": (base + timedelta(days=dias)).isoformat(),
                "intervaloDias": dias,
            })
    revisoes.sort(key=lambda r: (r["revisao"], r["materia"]))
    total = sum(b["duracaoMin"] for b in blocos)
    dias_com_estudo = [d for d in DIAS if carga_dia[d] > 0]
    return {
        "dataInicio": data_inicio.isoformat(),
        "totalBlocos": len(blocos),
        "cargaSemanalMin": total,
        "cargaPorMateria": [
            {"materia": m, "minutos": v}
            for m, v in sorted(carga_materia.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        "cargaPorDia": [{"dia": d, "minutos": carga_dia[d]} for d in DIAS],
        "diasComEstudo": dias_com_estudo,
        "diasLivres": [d for d in DIAS if carga_dia[d] == 0],
        "conflitos": conflitos,
        "revisoes": revisoes,
        "blocos": [
            {k: b[k] for k in ("dia", "materia", "inicio", "duracaoMin")} for b in blocos
        ],
    }


def constancia(registros, referencia: date = DATA_REFERENCIA, semanas: int = 5) -> dict:
    dias = set()
    for r in registros or []:
        dias.add(_data(r, referencia))
    ordenados = sorted(dias)
    melhor = atual = 0
    anterior = None
    for d in ordenados:
        atual = atual + 1 if anterior and (d - anterior).days == 1 else 1
        melhor = max(melhor, atual)
        anterior = d
    sequencia_atual = 0
    cursor = referencia
    while cursor in dias:
        sequencia_atual += 1
        cursor -= timedelta(days=1)
    # Grade: semanas colunas (antiga -> atual), 7 linhas seg..dom,
    # terminando no domingo da semana da referência.
    domingo = referencia + timedelta(days=6 - referencia.weekday())
    inicio_grade = domingo - timedelta(days=semanas * 7 - 1)
    grade = []
    for linha in range(7):
        grade.append([
            1 if (inicio_grade + timedelta(days=coluna * 7 + linha)) in dias else 0
            for coluna in range(semanas)
        ])
    janela = [d for d in ordenados if inicio_grade <= d <= domingo]
    return {
        "referencia": referencia.isoformat(),
        "totalDiasEstudados": len(ordenados),
        "sequenciaAtual": sequencia_atual,
        "melhorSequencia": melhor,
        "diasNaJanela": len(janela),
        "semanas": semanas,
        "inicioGrade": inicio_grade.isoformat(),
        "grade": grade,
    }


def demo_dados() -> dict:
    with open(_caminho_exemplo(), encoding="utf-8") as fh:
        return json.load(fh)


def _caminho_exemplo() -> str:
    import os
    return os.path.join(os.path.dirname(__file__), "..", "..", "exemplo", "rotina.json")


def executar_demo() -> dict:
    dados = demo_dados()
    blocos = validar_blocos(dados)
    return {
        "agente": "ara130",
        "dataReferencia": DATA_REFERENCIA.isoformat(),
        "rotina": analisar_rotina(blocos, _data(dados.get("dataInicio"), DATA_REFERENCIA)),
        "constancia": constancia(dados.get("registros", [])),
    }


def formatar_rotina(r: dict) -> str:
    linhas = [
        f"Semana de {r['dataInicio']}: {r['totalBlocos']} bloco(s), "
        f"{r['cargaSemanalMin']} min de estudo",
        "Carga por matéria:",
    ]
    for item in r["cargaPorMateria"]:
        linhas.append(f"  - {item['materia']}: {item['minutos']} min")
    linhas.append(
        "Dias com estudo: " + ", ".join(DIAS_NOME[d] for d in r["diasComEstudo"])
        + ("; livres: " + ", ".join(DIAS_NOME[d] for d in r["diasLivres"]) if r["diasLivres"] else "")
    )
    if r["conflitos"]:
        linhas.append("⚠ Conflitos de horário:")
        for c in r["conflitos"]:
            linhas.append(f"  - {DIAS_NOME[c['dia']]}: {c['descricao']}")
    else:
        linhas.append("Sem conflitos de horário.")
    linhas.append("Próximas revisões espaçadas:")
    for rev in r["revisoes"][:8]:
        linhas.append(
            f"  - {rev['revisao']} revisar {rev['materia']} "
            f"(+{rev['intervaloDias']}d do estudo de {rev['estudo']})"
        )
    return "\n".join(linhas)


def formatar_constancia(c: dict) -> str:
    return (
        f"Constância até {c['referencia']}: {c['totalDiasEstudados']} dia(s) estudados, "
        f"sequência atual de {c['sequenciaAtual']} dia(s), "
        f"melhor sequência de {c['melhorSequencia']} dia(s), "
        f"{c['diasNaJanela']} dia(s) nas últimas {c['semanas']} semanas."
    )


def texto_demo() -> str:
    d = executar_demo()
    return "\n".join([
        "ARA 130 · Hábitos de Estudo — demonstração (dados fictícios, offline)",
        f"Data de referência: {d['dataReferencia']}",
        "",
        formatar_rotina(d["rotina"]),
        "",
        formatar_constancia(d["constancia"]),
    ])


def grafico_svg() -> str:
    """Heatmap de constância (5 semanas × 7 dias) gerado pelo código."""
    c = executar_demo()["constancia"]
    W, H = 880, 460
    x0, y0, cel, passo = 150, 110, 52, 64
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" rx="24" fill="#04181c"/>',
        '<text x="48" y="52" font-family="DejaVu Sans, sans-serif" font-size="24" '
        'font-weight="bold" fill="#e6fbff">ARA 130 · Constância de estudo</text>',
        f'<text x="48" y="82" font-family="DejaVu Sans, sans-serif" font-size="15" '
        f'fill="#8fc7cf">últimas {c["semanas"]} semanas · sequência atual de '
        f'{c["sequenciaAtual"]} dias · melhor de {c["melhorSequencia"]}</text>',
    ]
    for linha, dia in enumerate(DIAS):
        y = y0 + linha * 44
        partes.append(
            f'<text x="{x0 - 16}" y="{y + 24}" text-anchor="end" '
            f'font-family="DejaVu Sans, sans-serif" font-size="15" fill="#8fc7cf">{dia}</text>'
        )
        for coluna in range(c["semanas"]):
            ativo = c["grade"][linha][coluna]
            cor = "#22d3ee" if ativo else "#0d2f36"
            partes.append(
                f'<rect x="{x0 + coluna * passo}" y="{y}" width="{cel}" height="34" '
                f'rx="9" fill="{cor}"/>'
            )
    partes.append(
        f'<text x="{x0 + c["semanas"] * passo + 30}" y="{y0 + 60}" '
        'font-family="DejaVu Sans, sans-serif" font-size="44" font-weight="bold" '
        f'fill="#22d3ee">{c["diasNaJanela"]}</text>'
    )
    partes.append(
        f'<text x="{x0 + c["semanas"] * passo + 30}" y="{y0 + 92}" '
        'font-family="DejaVu Sans, sans-serif" font-size="14" fill="#8fc7cf">'
        'dias estudados na janela</text>'
    )
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
