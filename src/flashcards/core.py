"""Núcleo do ARA 493 Flashcards: SM-2, baralhos locais e retenção.

Tudo local e determinístico: nenhuma função lê o relógio. Quem chama
passa a data de referência (a demo usa uma data fixa embutida).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from datetime import date, timedelta

DATA_DEMO = date(2026, 12, 14)
FACILIDADE_MINIMA = 1.3
FACILIDADE_INICIAL = 2.5
INTERVALO_MADURO = 21  # dias; convenção comum (Anki) para cartão maduro
LAPSO_LEECH = 3        # lapsos a partir dos quais o cartão vira "sanguessuga"


@dataclass
class Cartao:
    id: str
    frente: str
    verso: str
    baralho: str = "geral"
    tags: list = field(default_factory=list)
    repeticoes: int = 0
    facilidade: float = FACILIDADE_INICIAL
    intervalo: int = 0          # dias
    vencimento: str = ""        # ISO AAAA-MM-DD; vazio = novo, vence já
    lapsos: int = 0
    historico: list = field(default_factory=list)  # qualidades 0..5

    def para_dict(self) -> dict:
        return {
            "id": self.id, "frente": self.frente, "verso": self.verso,
            "baralho": self.baralho, "tags": list(self.tags),
            "repeticoes": self.repeticoes,
            "facilidade": round(self.facilidade, 2),
            "intervalo": self.intervalo, "vencimento": self.vencimento,
            "lapsos": self.lapsos, "historico": list(self.historico),
        }


def revisar(cartao: Cartao, qualidade: int, em: date) -> Cartao:
    """Aplica o SM-2 clássico (Wozniak) e devolve um cartão novo.

    qualidade 0..5 (0 = branco total, 5 = lembrança perfeita).
    Abaixo de 3, a sequência recomeça e o intervalo volta a 1 dia.
    O intervalo novo usa a facilidade *antes* do ajuste desta revisão.
    """
    if isinstance(qualidade, bool) or not isinstance(qualidade, int):
        raise ValueError("qualidade deve ser um inteiro de 0 a 5")
    if not 0 <= qualidade <= 5:
        raise ValueError("qualidade deve ser um inteiro de 0 a 5")
    if qualidade < 3:
        repeticoes, intervalo = 0, 1
        lapsos = cartao.lapsos + (1 if cartao.historico else 0)
    else:
        if cartao.repeticoes == 0:
            intervalo = 1
        elif cartao.repeticoes == 1:
            intervalo = 6
        else:
            intervalo = max(1, round(cartao.intervalo * cartao.facilidade))
        repeticoes = cartao.repeticoes + 1
        lapsos = cartao.lapsos
    ajuste = 0.1 - (5 - qualidade) * (0.08 + (5 - qualidade) * 0.02)
    facilidade = max(FACILIDADE_MINIMA, round(cartao.facilidade + ajuste, 4))
    return replace(
        cartao, repeticoes=repeticoes, facilidade=facilidade,
        intervalo=intervalo, lapsos=lapsos,
        vencimento=(em + timedelta(days=intervalo)).isoformat(),
        historico=list(cartao.historico) + [qualidade],
    )


def _data(cartao: Cartao, referencia: date) -> date:
    if not cartao.vencimento:
        return referencia
    return date.fromisoformat(cartao.vencimento)


def estatisticas(cartoes: list, referencia: date) -> dict:
    """Retrato do varal numa data: fila, retenção, previsão de 7 dias."""
    total = len(cartoes)
    vencidos = [c for c in cartoes if _data(c, referencia) <= referencia]
    atrasados = [c for c in cartoes if c.vencimento and _data(c, referencia) < referencia]
    novos = [c for c in cartoes if not c.historico]
    maduros = [c for c in cartoes if c.intervalo >= INTERVALO_MADURO]
    jovens = [c for c in cartoes if 0 < c.intervalo < INTERVALO_MADURO]
    revisoes = sum(len(c.historico) for c in cartoes)
    acertos = sum(1 for c in cartoes for q in c.historico if q >= 3)
    previsao = []
    for desloc in range(7):
        dia = referencia + timedelta(days=desloc)
        if desloc == 0:
            n = len(vencidos)  # atrasados entram na fila de hoje
        else:
            n = sum(1 for c in cartoes if _data(c, referencia) == dia)
        previsao.append({"data": dia.isoformat(), "cartoes": n})
    baralhos = {}
    for c in cartoes:
        b = baralhos.setdefault(c.baralho, {"cartoes": 0, "vencidos": 0,
                                            "revisoes": 0, "acertos": 0})
        b["cartoes"] += 1
        b["vencidos"] += 1 if c in vencidos else 0
        b["revisoes"] += len(c.historico)
        b["acertos"] += sum(1 for q in c.historico if q >= 3)
    for b in baralhos.values():
        b["retencao"] = round(100 * b["acertos"] / b["revisoes"], 1) if b["revisoes"] else None
    return {
        "referencia": referencia.isoformat(),
        "total": total,
        "vencidos": len(vencidos),
        "atrasados": len(atrasados),
        "para_hoje": len(vencidos) - len(atrasados),
        "futuros": total - len(vencidos),
        "novos": len(novos),
        "jovens": len(jovens),
        "maduros": len(maduros),
        "revisoes": revisoes,
        "acertos": acertos,
        "retencao": round(100 * acertos / revisoes, 1) if revisoes else None,
        "facilidade_media": round(sum(c.facilidade for c in cartoes) / total, 2) if total else None,
        "lapsos": sum(c.lapsos for c in cartoes),
        "sanguessugas": [c.id for c in cartoes if c.lapsos >= LAPSO_LEECH],
        "previsao_7d": previsao,
        "baralhos": dict(sorted(baralhos.items())),
        "fila": [c.id for c in sorted(vencidos, key=lambda c: (_data(c, referencia), c.id))],
    }


def cartoes_demo() -> list:
    """Baralho embutido da demo: 12 cartões, 3 baralhos, datas fixas."""
    dados = [
        ("c01", "Git: como reescrever os últimos 3 commits?",
         "git rebase -i HEAD~3 (pick/reword/squash)", "Git", ["rebase"],
         3, 2.60, 16, "2026-12-14", 0, [5, 4, 5]),
        ("c02", "Git: recuperei um commit apagado com qual comando?",
         "git reflog, depois git reset --hard <hash>", "Git", ["reflog"],
         2, 2.50, 6, "2026-12-13", 1, [3, 4, 2, 4]),
        ("c03", "Git: achar o commit que quebrou o build?",
         "git bisect start / bad / good <tag>", "Git", ["bisect"],
         1, 2.36, 1, "2026-12-14", 1, [2, 3]),
        ("c04", "Git: stash pop ou stash apply?",
         "pop aplica e apaga; apply mantém na pilha", "Git", ["stash"],
         0, 2.50, 0, "2026-12-14", 0, []),
        ("c05", "Python: o que o GIL impede?",
         "Duas threads executando bytecode ao mesmo tempo", "Python", ["gil"],
         4, 2.70, 35, "2026-12-20", 0, [5, 5, 4, 5]),
        ("c06", "Python: dataclass imutável se declara como?",
         "@dataclass(frozen=True)", "Python", ["dataclass"],
         3, 2.50, 15, "2026-12-12", 1, [4, 2, 4, 4]),
        ("c07", "Python: delegar a um subgerador?",
         "yield from iteravel", "Python", ["geradores"],
         2, 2.36, 6, "2026-12-15", 1, [3, 2, 4]),
        ("c08", "Python: para que serve __slots__?",
         "Sem __dict__ por instância: menos memória", "Python", ["memoria"],
         5, 2.80, 62, "2027-01-10", 0, [5, 4, 5, 5, 4]),
        ("c09", "HTTP: 304 significa o quê?",
         "Not Modified: use a cópia do cache", "HTTP", ["cache"],
         3, 2.60, 16, "2026-12-14", 0, [4, 5, 4]),
        ("c10", "HTTP: ETag fraco começa com…?",
         'W/ — ex.: W/"abc123"', "HTTP", ["etag"],
         1, 2.18, 1, "2026-12-11", 3, [1, 2, 4, 2, 3]),
        ("c11", "HTTP: no-store × no-cache?",
         "no-store não guarda; no-cache guarda e revalida", "HTTP", ["cache"],
         2, 2.50, 6, "2026-12-16", 0, [4, 4]),
        ("c12", "HTTP: 429 pede o quê no cabeçalho?",
         "Retry-After: quando tentar de novo", "HTTP", ["limites"],
         0, 2.50, 0, "2026-12-14", 0, []),
    ]
    return [Cartao(id=d[0], frente=d[1], verso=d[2], baralho=d[3], tags=d[4],
                   repeticoes=d[5], facilidade=d[6], intervalo=d[7],
                   vencimento=d[8], lapsos=d[9], historico=list(d[10]))
            for d in dados]


def analisar_demo() -> dict:
    cartoes = cartoes_demo()
    stats = estatisticas(cartoes, DATA_DEMO)
    exemplo = cartoes[0]  # c01: rep 3, EF 2.60, intervalo 16
    simulacao = []
    for q in (2, 3, 4, 5):
        novo = revisar(exemplo, q, DATA_DEMO)
        simulacao.append({"qualidade": q, "repeticoes": novo.repeticoes,
                          "facilidade": round(novo.facilidade, 2),
                          "intervalo": novo.intervalo,
                          "vencimento": novo.vencimento})
    return {"cartoes": [c.para_dict() for c in cartoes],
            "estatisticas": stats, "simulacao_c01": simulacao}


def ler_baralho(texto: str) -> list:
    """Lê um baralho local em TSV ou JSON.

    TSV: uma linha por cartão, colunas separadas por TAB:
    frente <TAB> verso [<TAB> baralho [<TAB> tag1,tag2]]
    Linhas vazias e começando com # são ignoradas.
    JSON: lista de objetos com frente/verso (e campos opcionais do SM-2).
    """
    texto = texto.strip()
    if not texto:
        raise ValueError("baralho vazio")
    if texto.startswith("["):
        try:
            itens = json.loads(texto)
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON inválido: {exc.msg}") from exc
        cartoes = []
        for i, item in enumerate(itens, 1):
            if not isinstance(item, dict) or not item.get("frente") or not item.get("verso"):
                raise ValueError(f"item {i} do JSON sem frente/verso")
            cartoes.append(Cartao(
                id=str(item.get("id") or f"c{i:02d}"),
                frente=str(item["frente"]), verso=str(item["verso"]),
                baralho=str(item.get("baralho") or "geral"),
                tags=[str(t) for t in item.get("tags", [])],
                repeticoes=int(item.get("repeticoes", 0)),
                facilidade=float(item.get("facilidade", FACILIDADE_INICIAL)),
                intervalo=int(item.get("intervalo", 0)),
                vencimento=str(item.get("vencimento", "")),
                lapsos=int(item.get("lapsos", 0)),
                historico=[int(q) for q in item.get("historico", [])],
            ))
        return cartoes
    cartoes = []
    for numero, linha in enumerate(texto.splitlines(), 1):
        linha = linha.rstrip("\n")
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        colunas = [c.strip() for c in linha.split("\t")]
        if len(colunas) < 2 or not colunas[0] or not colunas[1]:
            raise ValueError(f"linha {numero}: esperava frente<TAB>verso")
        cartoes.append(Cartao(
            id=f"c{len(cartoes) + 1:02d}", frente=colunas[0], verso=colunas[1],
            baralho=colunas[2] if len(colunas) > 2 and colunas[2] else "geral",
            tags=[t.strip() for t in colunas[3].split(",") if t.strip()]
            if len(colunas) > 3 else [],
        ))
    if not cartoes:
        raise ValueError("baralho sem cartões")
    return cartoes
