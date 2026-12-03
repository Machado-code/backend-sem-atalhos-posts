"""Lê o banco de pautas (pautas/banco-de-pautas.md): Fila, desafios, dicas e vendas."""
import re

from .comum import ROOT

BANCO = ROOT / "pautas" / "banco-de-pautas.md"


def _texto():
    return BANCO.read_text(encoding="utf-8")


def _tabela(md, cabecalho):
    """Linhas de uma tabela markdown cuja primeira linha começa com `cabecalho`."""
    linhas = md.split("\n")
    for i, l in enumerate(linhas):
        if l.startswith(cabecalho):
            out = []
            for l2 in linhas[i + 2:]:
                if not l2.startswith("|"):
                    break
                out.append([c.strip() for c in l2.strip().strip("|").split("|")])
            return out
    return []


def fila():
    return [{"semana": int(c[0]), "desafio": c[1], "seg": c[2], "qua": c[3], "sex": c[4], "status": c[5]}
            for c in _tabela(_texto(), "| Semana |")]


def dica(id_):
    for c in _tabela(_texto(), "| ID | Guia | Tema |"):
        if c[0] == id_:
            return {"id": c[0], "guia": int(c[1]), "tema": c[2], "slides": [s.strip() for s in c[3].split(" · ")]}
    return None


def venda(id_):
    for c in _tabela(_texto(), "| ID | Tema | Observação |"):
        if c[0] == id_:
            return {"id": c[0], "tema": c[1], "obs": c[2]}
    return None


def desafio(id_):
    """Campos de um desafio (### Dxx · Guia N, bug M · Título)."""
    md = _texto()
    m = re.search(rf"^### {re.escape(id_)} · (.+?)$(.*?)(?=^### |^## )", md, re.S | re.M)
    if not m:
        return None
    partes = [p.strip() for p in m.group(1).split(" · ")]
    corpo = m.group(2)
    d = {"id": id_, "cabecalho": m.group(1), "titulo": partes[-1], "bruto": f"### {id_} · {m.group(1)}{corpo}".strip()}
    g = re.search(r"Guia (\d)", m.group(1))
    d["guia"] = int(g.group(1)) if g else None
    bloco = re.search(r"```(\w*)\n(.*?)```", corpo, re.S)
    d["linguagem"] = (bloco.group(1) or "text") if bloco else None
    d["codigo"] = bloco.group(2).rstrip("\n") if bloco else None
    for campo, chave in (("Gancho", "gancho"), ("Pergunta", "pergunta"), ("Explicação", "explicacao")):
        x = re.search(rf"^- {campo}: (.+)$", corpo, re.M)
        d[chave] = x.group(1).strip() if x else None
    alt = re.search(r"^- Alternativas: (.+)$", corpo, re.M)
    d["alternativas"] = {}
    if alt:
        for p in alt.group(1).split(" · "):
            mm = re.match(r"([A-D])\) (.+)", p.strip())
            if mm:
                d["alternativas"][mm.group(1)] = mm.group(2).strip()
    r = re.search(r"^- Resposta: \*\*([A-D])\*\*\s*(?:\((.+)\))?", corpo, re.M)
    d["resposta"] = r.group(1) if r else None
    d["resposta_nota"] = r.group(2) if r and r.group(2) else None
    return d


def saida_provavel(d):
    """Melhor palpite da saída do programa a partir da resposta e dos comentários '// x' e '// ?'.
    Devolve (saida, excecao), com None no que não der para saber."""
    if d.get("linguagem") != "csharp" or not d.get("codigo") or not d.get("resposta"):
        return None, None
    resp = d["alternativas"].get(d["resposta"], "")
    exc = re.search(r"\b(\w+Exception)\b", d.get("resposta_nota") or "")
    if exc or resp.lower().startswith("exceção"):
        return None, exc.group(1) if exc else None
    if "compilação" in resp.lower():
        return None, None
    # Cada Console.WriteLine imprime uma linha; '// x' no fim da instrução diz o valor, '// ?' é a resposta.
    linhas = d["codigo"].split("\n")
    saidas, aberto = [], False
    for l in linhas:
        if "Console.WriteLine(" in l:
            aberto = True
        if aberto and l.rstrip().split("//")[0].rstrip().endswith(");"):
            aberto = False
            c = re.search(r"//\s*(.+)$", l)
            saidas.append(resp if not c or c.group(1).strip() == "?" else c.group(1).strip())
    if len(saidas) == 1 or not saidas:
        return resp, None
    return "\n".join(saidas), None
