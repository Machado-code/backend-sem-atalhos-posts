"""Checagem semanal: o que está dando mais resultado, por código, para gastar pouco.

  python3 -m gerador metricas <entrada.json>     junta os números dos posts com a pauta de cada um,
                                                 grava pautas/metricas.csv e mostra o resumo
  python3 -m gerador trocar-desafio N M          troca o desafio (e o formato de segunda) entre as
                                                 semanas N e M da Fila; a quarta e a sexta ficam

A entrada é uma lista JSON, um item por post publicado, com o que o Buffer devolve em
list_posts (status sent, includeMetrics), só com números:
  {"id": "...", "canal": "instagram" | "linkedin", "data": "AAAA-MM-DD",
   "alcance": 0, "impressoes": 0, "comentarios": 0, "reacoes": 0,
   "compartilhamentos": 0, "salvamentos": 0, "visualizacoes": 0}
Campos ausentes valem 0. O id do Buffer não repete: rodar de novo atualiza os números.

A pauta de cada post sai da data: semana da Fila (a semana 1 começa em 23/11/2026) e dia
(segunda = desafio, quarta = resposta, sexta = dica, venda ou quadro). Interação = comentários
+ reações + compartilhamentos + salvamentos. Com menos de 4 semanas de dados, só descreve; a
partir de 4, recomenda.
"""
import csv
import datetime as dt
import json
import pathlib
import re
import statistics

from . import banco
from .comum import ROOT
from .plano import SEMANA_1

CSV = ROOT / "pautas" / "metricas.csv"
CAMPOS = ["id", "canal", "data", "semana", "dia", "tipo", "formato", "pauta", "tema",
          "alcance", "impressoes", "comentarios", "reacoes", "compartilhamentos", "salvamentos",
          "visualizacoes", "atualizado"]
NUMEROS = ["alcance", "impressoes", "comentarios", "reacoes", "compartilhamentos", "salvamentos", "visualizacoes"]
DIAS = {0: "seg", 2: "qua", 4: "sex"}
FORMATOS_DESAFIO = ["A–D", "PR", "Parece certo", "Qual você usaria?"]
MIN_SEMANAS = 4


# ------------------------------------------------------------------ pauta de cada post
def _tema_desafio(id_):
    d = banco.desafio(id_) or {}
    if d.get("linguagem") == "sql" or d.get("guia") == 3:
        return "SQL"
    if d.get("guia"):
        return f"Guia {d['guia']}"
    return "C#" if d.get("linguagem") == "csharp" else "?"


def pauta_do_post(data):
    """(semana, dia, tipo, formato, pauta, tema) a partir da data do post."""
    semana = (data - SEMANA_1).days // 7 + 1
    dia = DIAS.get(data.weekday(), "outro")
    linha = next((l for l in banco.fila() if l["semana"] == semana), None)
    if not linha or dia == "outro":
        return semana, dia, "fora da fila", "?", "?", "?"
    if dia == "seg":
        return semana, dia, "desafio", linha["seg"], linha["desafio"], _tema_desafio(linha["desafio"])
    if dia == "qua":
        return semana, dia, "resposta", linha["qua"], linha["desafio"], _tema_desafio(linha["desafio"])
    sex = linha["sex"]
    id_ = sex.split(" · ")[0].strip()
    if re.fullmatch(r"T\d+", id_):
        d = banco.dica(id_) or {}
        tema = "SQL" if d.get("guia") == 3 else (f"Guia {d['guia']}" if d.get("guia") else "?")
        return semana, dia, "dica", sex.split(" · ")[1].strip() if " · " in sex else "?", id_, tema
    if re.fullmatch(r"V\d+", id_):
        return semana, dia, "venda", "venda", id_, "Dev Raiz"
    return semana, dia, "quadro", sex, sex, "?"


# ------------------------------------------------------------------ histórico (CSV)
def _ler_csv():
    if not CSV.exists():
        return {}
    with CSV.open(encoding="utf-8", newline="") as f:
        return {l["id"]: l for l in csv.DictReader(f)}


def _gravar_csv(linhas):
    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for l in sorted(linhas.values(), key=lambda l: (l["data"], l["canal"])):
            w.writerow(l)


def atualizar(entrada):
    hist = _ler_csv()
    hoje = dt.date.today().isoformat()
    for p in entrada:
        data = dt.date.fromisoformat(p["data"][:10])
        semana, dia, tipo, formato, pauta, tema = pauta_do_post(data)
        hist[p["id"]] = {"id": p["id"], "canal": p["canal"], "data": data.isoformat(), "semana": semana,
                         "dia": dia, "tipo": tipo, "formato": formato, "pauta": pauta, "tema": tema,
                         **{k: int(p.get(k) or 0) for k in NUMEROS}, "atualizado": hoje}
    _gravar_csv(hist)
    return list(hist.values())


# ------------------------------------------------------------------ resumo
def _n(l, k):
    return int(l[k] or 0)


def _interacao(l):
    return sum(_n(l, k) for k in ("comentarios", "reacoes", "compartilhamentos", "salvamentos"))


def _grupo(linhas, chave):
    g = {}
    for l in linhas:
        g.setdefault(l[chave], []).append(l)
    return g


def _med(vals):
    return statistics.median(vals) if vals else 0


def resumo(linhas):
    saida = []
    semanas = sorted({int(l["semana"]) for l in linhas if l["tipo"] != "fora da fila"})
    saida.append(f"Dados: {len(linhas)} posts, semanas {semanas[0] if semanas else '-'} a {semanas[-1] if semanas else '-'} "
                 f"({len(semanas)} semanas).")
    recomendar = len(semanas) >= MIN_SEMANAS
    melhores = {}
    for canal, ls in sorted(_grupo(linhas, "canal").items()):
        med_alc = _med([_n(l, "alcance") for l in ls])
        saida.append(f"\n{canal.upper()} (mediana de alcance {med_alc:g})")
        top = sorted(ls, key=lambda l: (_interacao(l), _n(l, "alcance")), reverse=True)[:3]
        for l in top:
            destaque = " ← fora da curva" if med_alc and _n(l, "alcance") >= 5 * med_alc else ""
            saida.append(f"  {l['data']} {l['tipo']} {l['formato']} ({l['pauta']}, {l['tema']}): "
                         f"alcance {_n(l, 'alcance')}, interação {_interacao(l)}{destaque}")
        for chave, nome in (("formato", "Formato"), ("tema", "Tema")):
            partes = []
            for k, g in sorted(_grupo(ls, chave).items(), key=lambda kv: -_med([_interacao(l) for l in kv[1]])):
                partes.append(f"{k} {_med([_n(l, 'alcance') for l in g]):g}/{_med([_interacao(l) for l in g]):g} (n={len(g)})")
            saida.append(f"  {nome} (alcance/interação, medianas): " + "; ".join(partes))
        # post fora da curva (10x a mediana de alcance): o formato e o tema dele já contam;
        # com mais de um, vale o de maior alcance (percorre do menor para o maior)
        for l in sorted(ls, key=lambda l: _n(l, "alcance")):
            if med_alc and _n(l, "alcance") >= 10 * med_alc and l["tipo"] in ("desafio", "resposta", "dica"):
                if l["tipo"] == "desafio":
                    melhores.setdefault("formato", {})[canal] = l["formato"]
                melhores.setdefault("tema", {})[canal] = l["tema"]
        # melhores formato de desafio e tema, com pelo menos 2 posts
        des = [l for l in ls if l["tipo"] == "desafio"]
        cand = {k: g for k, g in _grupo(des, "formato").items() if len(g) >= 2}
        if cand and canal not in melhores.get("formato", {}):
            melhores.setdefault("formato", {})[canal] = max(cand, key=lambda k: _med([_interacao(l) for l in cand[k]]))
        temas = {k: g for k, g in _grupo([l for l in ls if l["tipo"] in ("desafio", "resposta", "dica")], "tema").items()
                 if len(g) >= 2}
        if temas and canal not in melhores.get("tema", {}):
            melhores.setdefault("tema", {})[canal] = max(temas, key=lambda k: _med([_interacao(l) for l in temas[k]]))
    if not recomendar:
        saida.append(f"\nMenos de {MIN_SEMANAS} semanas de dados: só descrevo, sem recomendar troca.")
        return "\n".join(saida)
    saida.append("\nRecomendação:")
    for canal in sorted(melhores.get("formato", {})):
        saida.append(f"  {canal}: desafio que mais engaja = {melhores['formato'][canal]}"
                     + (f"; tema = {melhores['tema'][canal]}" if canal in melhores.get("tema", {}) else ""))
    saida.append(sugestao_troca(melhores))
    return "\n".join(saida)


def sugestao_troca(melhores):
    """Se um desafio mais alinhado ao que funciona estiver mais adiante na Fila, sugere a troca."""
    fila = [l for l in banco.fila() if l["status"] == "pendente"]
    if not fila or not melhores:
        return "  Sem sugestão de troca."
    formatos = set(melhores.get("formato", {}).values())
    temas = set(melhores.get("tema", {}).values())

    def pontos(l):
        return (l["seg"] in formatos) + (_tema_desafio(l["desafio"]) in temas)

    atual = fila[0]
    candidatos = [l for l in fila[1:6] if pontos(l) > pontos(atual) and _troca_possivel(atual, l)]
    if not candidatos:
        return (f"  Semana {atual['semana']} ({atual['desafio']}, {atual['seg']}, {_tema_desafio(atual['desafio'])}) "
                "já está alinhada ao que funciona: manter.")
    c = max(candidatos, key=pontos)
    return (f"  Sugestão: trocar o desafio da semana {atual['semana']} ({atual['desafio']}, {atual['seg']}, "
            f"{_tema_desafio(atual['desafio'])}) pelo da semana {c['semana']} ({c['desafio']}, {c['seg']}, "
            f"{_tema_desafio(c['desafio'])}): python3 -m gerador trocar-desafio {atual['semana']} {c['semana']}")


# ------------------------------------------------------------------ troca na Fila
def _sql(id_):
    return (banco.desafio(id_) or {}).get("linguagem") == "sql"


def _troca_possivel(a, b):
    """O Reels "cronômetro do bug" roda C#: desafio de SQL não vai para semana de Reels."""
    return not ((a["qua"] == "Reels" and _sql(b["desafio"])) or (b["qua"] == "Reels" and _sql(a["desafio"])))


def trocar_desafio(n, m):
    """Troca as colunas Desafio e Seg entre as semanas n e m (pendentes) da Fila."""
    md = banco.BANCO.read_text(encoding="utf-8")
    linhas = md.split("\n")
    idx = {}
    for i, l in enumerate(linhas):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.startswith("|") else []
        if len(c) >= 6 and c[0].isdigit() and int(c[0]) in (n, m):
            idx[int(c[0])] = (i, c)
    if set(idx) != {n, m}:
        raise SystemExit(f"semanas {n} e {m} não encontradas na Fila")
    for k in (n, m):
        if idx[k][1][5] != "pendente":
            raise SystemExit(f"a semana {k} não está pendente: não troco")
    la = {"desafio": idx[n][1][1], "qua": idx[n][1][3]}
    lb = {"desafio": idx[m][1][1], "qua": idx[m][1][3]}
    if not _troca_possivel(la, lb):
        raise SystemExit("desafio de SQL não vai para semana de Reels (o Reels roda C#): não troco")
    (i, a), (j, b) = idx[n], idx[m]
    a[1], b[1] = b[1], a[1]
    a[2], b[2] = b[2], a[2]
    linhas[i] = "| " + " | ".join(a) + " |"
    linhas[j] = "| " + " | ".join(b) + " |"
    banco.BANCO.write_text("\n".join(linhas), encoding="utf-8")
    print(f"Fila: semana {n} agora tem {a[1]} ({a[2]}); semana {m} tem {b[1]} ({b[2]}).")


def main(argv):
    if argv[0] == "trocar-desafio":
        trocar_desafio(int(argv[1]), int(argv[2]))
        return 0
    entrada = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    print(resumo(atualizar(entrada)))
    return 0
