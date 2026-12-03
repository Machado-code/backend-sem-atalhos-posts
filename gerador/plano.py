"""Plano da semana e fichas pré-preenchidas a partir da Fila do banco de pautas.

  python3 -m gerador plano [--semana N]                 o que sai na semana e as regras dela (curto)
  python3 -m gerador esqueleto [--semana N] [--forcar]  cria fichas/AAAA-MM/semana-NN/ com as 3 fichas

Sem --semana, usa a primeira semana `pendente` da Fila. Tudo o que já está no banco (código,
alternativas, resposta, explicação, datas, nomes, hashtags e as chamadas de cada fase) vem
pronto; o que é criação fica marcado com PREENCHER, e o gerador não deixa passar ficha com
PREENCHER. O trecho do banco de cada pauta vai como comentário no topo da ficha, para não ser
preciso ler o banco inteiro.
"""
import datetime as dt
import pathlib
import re

import yaml

from . import banco
from .comum import ROOT

SEMANA_1 = dt.date(2026, 11, 23)          # segunda da semana 1 da Fila
P = "PREENCHER"
AMOSTRA = "Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct."
SITE = "https://sematalhos.dev.br"
GUIAS = [("Debugging sem IA", "3 a 4 h"), ("API REST em .NET", "6 a 8 h"), ("SQL na mão", "5 a 6 h"),
         ("Servidor HTTP do zero", "4 a 5 h"), ("Treino para entrevista", "8 a 10 h")]
FORMATO_SEG = {"A–D": "a-d", "A-D": "a-d", "PR": "pr", "Parece certo": "parece-certo",
               "Qual você usaria?": "qual-usaria"}
FORMATO_SEX = {"Passo a passo": "passo-a-passo", "Antes e depois": "antes-e-depois",
               "Mito ou verdade": "mito-ou-verdade", "Comparação": "comparacao", "Anatomia": "anatomia",
               "Humor leve": "humor-leve", "Humor com lição": "humor-com-licao", "Bug real": "bug-real",
               "Dev Raiz responde": "dev-raiz-responde"}


# ------------------------------------------------------------------ YAML legível (blocos |)
class _Dumper(yaml.SafeDumper):
    pass


def _str(dumper, data):
    if "\n" in data:
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", data)


_Dumper.add_representer(str, _str)


def _yaml(d):
    return yaml.dump(d, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100)


# ------------------------------------------------------------------ plano
def _sexta(txt):
    """'T09 · Passo a passo' | 'V03' | 'Humor leve' | 'Bug real (tema)' | 'Dev Raiz responde (sem…: Humor leve)'."""
    m = re.match(r"(T\d+) · (.+)", txt)
    if m:
        return {"tipo": "dica", "id": m.group(1), "formato": FORMATO_SEX[m.group(2).strip()]}
    if re.fullmatch(r"V\d+", txt):
        return {"tipo": "venda", "id": txt, "formato": "venda"}
    m = re.match(r"([^(]+?)\s*(?:\((.+)\))?$", txt)
    nome, extra = m.group(1).strip(), m.group(2)
    s = {"tipo": "quadro", "id": None, "formato": FORMATO_SEX.get(nome, nome), "extra": extra}
    if s["formato"] == "dev-raiz-responde":
        perg = ROOT / "pautas" / "perguntas.md"
        tem = perg.exists() and re.search(r"^- (?!.*\busada\b).+", perg.read_text(encoding="utf-8"), re.M)
        if not tem and extra and ":" in extra:
            s["formato"] = FORMATO_SEX.get(extra.split(":", 1)[1].strip(), "humor-leve")
            s["nota"] = "sem pergunta real em pautas/perguntas.md: vale o substituto da Fila"
    return s


def plano(semana=None):
    fila = banco.fila()
    linha = next((l for l in fila if (l["semana"] == semana if semana else l["status"] == "pendente")), None)
    if not linha:
        raise SystemExit("nenhuma semana pendente na Fila" if not semana else f"semana {semana} não está na Fila")
    n = linha["semana"]
    seg = SEMANA_1 + dt.timedelta(weeks=n - 1)
    d = banco.desafio(linha["desafio"])
    sex = _sexta(linha["sex"])
    if sex["tipo"] == "dica":
        sex["banco"] = banco.dica(sex["id"])
    elif sex["tipo"] == "venda":
        sex["banco"] = banco.venda(sex["id"])
    fase = "sem-link" if n <= 2 else ("lancamento" if n <= 4 else "normal")
    reels = linha["qua"].lower().startswith("reels")
    amostra = "qua" if reels or sex["formato"] == "venda" else "sex"
    return {
        "semana": n, "status": linha["status"], "desafio": d,
        "seg": {"data": seg, "formato": FORMATO_SEG.get(linha["seg"], linha["seg"])},
        "qua": {"data": seg + dt.timedelta(days=2), "tipo": "reels-cronometro" if reels else "resposta"},
        "sex": {"data": seg + dt.timedelta(days=4), **sex},
        "fase": fase, "amostra": amostra,
        "hashtags": "#sql #backend #dotnet" if d and d.get("linguagem") == "sql" else "#dotnet #csharp #backend",
        "pasta": ROOT / "fichas" / seg.strftime("%Y-%m") / f"semana-{n:02d}",
    }


def resumo(p):
    d, sex = p["desafio"], p["sex"]
    fase = {"sem-link": "sem link no post (o link fica no perfil)",
            "lancamento": "a resposta termina citando o Guia e com o link",
            "normal": "menção leve ao guia na resposta; venda só nas pautas V"}[p["fase"]]
    ext = sex.get("banco") or {}
    linhas = [
        f"Semana {p['semana']} ({p['status']}): fichas em {p['pasta'].relative_to(ROOT)}",
        f"Seg {p['seg']['data']:%d/%m}: {d['id']} · {d['titulo']} ({p['seg']['formato']}, {d.get('linguagem')})",
        f"Qua {p['qua']['data']:%d/%m}: resposta do {d['id']} ({p['qua']['tipo']}), Guia {d.get('guia')}",
        re.sub(r" +", " ", f"Sex {p['sex']['data']:%d/%m}: {sex.get('id') or ''} {ext.get('tema', '')} ({sex['formato']})"),
        f"Fase: {fase}",
        f"AMOSTRA: só no Instagram de {'quarta' if p['amostra'] == 'qua' else 'sexta'}",
        f"Hashtags: {p['hashtags']}",
    ]
    if sex.get("extra"):
        linhas.append(f"Sexta, observação da Fila: {sex['extra']}")
    if sex.get("nota"):
        linhas.append(f"Sexta: {sex['nota']}")
    return "\n".join(linhas)


# ------------------------------------------------------------------ fichas
def _cabecalho(titulo, bruto):
    corpo = "\n".join(f"# {l}" if l else "#" for l in bruto.strip().split("\n"))
    return f"# {titulo}\n# Gerada por `python3 -m gerador esqueleto`; troque todo PREENCHER antes de gerar.\n#\n{corpo}\n\n"


def _fase_resposta(p, canal):
    g = p["desafio"].get("guia")
    if not g or p["fase"] == "sem-link":
        return ""
    if p["fase"] == "lancamento":
        return f"Esse é um dos detalhes que o Guia {g} treina. " + ("O link está no perfil." if canal == "ig" else SITE)
    return f"Esse tipo de detalhe é treinado no Guia {g} do Dev Raiz."


def _cap(t):
    return t[:1].upper() + t[1:] if t else t


def _legenda(t):
    """Texto do banco para legenda: sem marcação de markdown (o Instagram mostra os símbolos)."""
    return _cap(re.sub(r"\*\*|`", "", t or ""))


def _junta(*partes):
    return "\n\n".join(x.strip() for x in partes if x and x.strip()) + "\n"


def ficha_seg(p):
    d, fmt = p["desafio"], p["seg"]["formato"]
    reels = p["qua"]["tipo"] == "reels-cronometro"
    quarta = "Na quarta eu mostro, com o cronômetro correndo." if reels else "Na quarta eu mostro a resposta."
    cta = {"a-d": "Comenta só a letra. " + quarta,
           "parece-certo": "Sem rodar e sem perguntar pra IA: o que está errado aqui? Aponta nos comentários. " + quarta,
           "pr": "Você aprovaria esse PR? Aprova ou pede mudança, e comenta o porquê.",
           "qual-usaria": "Qual você usaria, A ou B? Comenta o porquê. Na quarta eu conto qual eu uso."}[fmt]
    f = {"tipo": "desafio", "formato": fmt, "data": p["seg"]["data"].isoformat(), "semana": p["semana"],
         "numero": p["semana"], "saida": f"posts/{p['seg']['data']:%Y-%m}/desafio-{p['semana']:02d}"}
    if d.get("linguagem") and d["linguagem"] != "csharp":
        f["linguagem"] = d["linguagem"]
    pergunta = (d.get("pergunta") or "").strip()
    if pergunta:
        f["sub"] = _cap(pergunta)
    cod = d.get("codigo") or P
    if fmt == "pr":
        f["pr_titulo"] = f"{P}: título curto do PR (tema: {d['titulo']})"
        f["pr_numero"] = 100 + p["semana"]
        f["codigo"] = "\n".join(("+ " + l) if l.strip() else "" for l in cod.split("\n"))
    elif fmt == "qual-usaria":
        a, b = _divide_ab(cod)
        f["codigo_a"], f["codigo_b"] = a, b or f"{P}: a outra versão (a correção da explicação)"
    else:
        f["codigo"] = cod
    if fmt == "a-d":
        f["opcoes"] = d["alternativas"] or {k: P for k in "ABCD"}
    _csharp(f, d)
    alts = "\n".join(f"{k}) {v}" for k, v in d["alternativas"].items()) if fmt == "a-d" else ""
    f["alt"] = f"{P}: descreva a imagem (título do formato, o código linha a linha{', as alternativas' if fmt == 'a-d' else ''})."
    f["instagram"] = _junta(_legenda(d.get("gancho")) or P, _legenda(pergunta), alts, cta, p["hashtags"])
    f["linkedin"] = _junta(_legenda(d.get("gancho")) or P,
                           f"{P}: 1 ou 2 parágrafos curtos de contexto profissional (onde isso aparece no trabalho).",
                           cta.replace("Comenta só a letra.", "A, B, C ou D? Responde nos comentários."), p["hashtags"])
    return f


def _divide_ab(cod):
    m = re.split(r"^\s*(?://|--)\s*B\s*$", cod, flags=re.M)
    if len(m) == 2:
        a = re.sub(r"^\s*(?://|--)\s*A\s*$\n?", "", m[0], flags=re.M).rstrip("\n")
        return a, m[1].strip("\n")
    return cod, None


def _csharp(f, d):
    if d.get("linguagem") != "csharp" or not d.get("codigo"):
        f["csharp"] = False
        f["csharp_motivo"] = d.get("resposta_nota") or f"código em {d.get('linguagem') or 'texto'}"
        return
    if d.get("pergunta") and "imprim" not in d["pergunta"].lower():
        f["csharp"] = False
        f["csharp_motivo"] = "a pergunta não é sobre a saída do programa"
        return
    saida, exc = banco.saida_provavel(d)
    if exc:
        f["csharp"] = {"excecao": exc}
    elif saida:
        f["csharp"] = {"saida": saida}
    else:
        f["csharp"] = False
        f["csharp_motivo"] = "a resposta é erro de compilação"
    if f.get("formato") == "qual-usaria" and f["csharp"]:
        f["csharp"] = [{"nome": "versão A", "programa": f["codigo_a"], **f["csharp"]}]


def _frases(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ`\"])", t or "") if s.strip()]


def ficha_qua(p):
    d = p["desafio"]
    letra = d.get("resposta") or P
    alt = d["alternativas"].get(letra, P)
    exp = d.get("explicacao") or P
    amostra = AMOSTRA if p["amostra"] == "qua" else ""
    base = {"data": p["qua"]["data"].isoformat(), "semana": p["semana"],
            "saida": f"posts/{p['qua']['data']:%Y-%m}/resposta-{p['semana']:02d}"}
    if p["qua"]["tipo"] == "resposta":
        fr = [_cap(x) for x in _frases(exp)]
        f = {"tipo": "resposta", **base, "numero": p["semana"], "resposta": f"{letra}) {alt}",
             "sub": fr[0] if fr else P, "codigo": d.get("codigo") or P, "destacar": [],
             "final": fr[1:] or [P]}
        if d.get("linguagem") and d["linguagem"] != "csharp":
            f["linguagem"] = d["linguagem"]
        f["alt"] = f"{P}: descreva a imagem (resposta {letra}, o código e a explicação)."
        f["instagram"] = _junta(f"Resposta: {letra}) {alt}.", _legenda(exp), _fase_resposta(p, "ig"), amostra, p["hashtags"])
        f["linkedin"] = _junta(f"Resposta do desafio de segunda: {letra}) {alt}.", _legenda(exp),
                               f"{P}: 1 parágrafo curto sobre por que isso importa no trabalho.",
                               _fase_resposta(p, "li"), p["hashtags"])
        return f
    cod = (d.get("codigo") or P).replace("\n\n", "\n")
    f = {"tipo": "reels-cronometro", **base,
         "codigo": f"{P}: até 6 linhas de 40 caracteres, com o bug entre [[ ]]\n" + cod,
         "correcao": f"{P}: texto que entra antes do [[bug]] (ex.: \"(double)\")",
         "saida_errada": f"{P}: saída errada com *valor* marcado (resposta: {alt})",
         "saida_certa": f"{P}: saída corrigida com *valor* marcado",
         "watch": f"{P}: expressão  →  *valor*",
         "legendas": [f"{P}: código (ex.: Código que a IA sugeriu. Parece *certo*.)",
                      f"{P}: saída errada", f"{P}: breakpoint", f"{P}: explicação curta", f"{P}: correção"],
         "csharp": d.get("linguagem") == "csharp"}
    if d.get("linguagem") == "sql":
        f.update(arquivo="consulta.sql", comando="psql -f consulta.sql", csharp=False,
                 csharp_motivo=d.get("resposta_nota") or "SQL")
    f["instagram"] = _junta("Achou antes do cronômetro?", _legenda(exp), _fase_resposta(p, "ig"), amostra, p["hashtags"])
    f["linkedin"] = _junta("A resposta do desafio de segunda, em 25 segundos.", _legenda(exp),
                           f"{P}: 1 parágrafo curto sobre o caminho sem IA (rodar, desconfiar, breakpoint).",
                           _fase_resposta(p, "li"), "Quanto tempo você levou para achar?", p["hashtags"])
    return f


def _slide(titulo, num=None, sub=None, blocos=None):
    s = {}
    if num:
        s["num"] = num
    s["titulo"] = titulo
    if sub:
        s["sub"] = sub
    s["blocos"] = blocos or [{"texto": f"{P}: conteúdo do slide"}]
    s["alt"] = f"{P}: descreva o slide"
    return s


def ficha_sex(p):
    sex, n = p["sex"], p["semana"]
    data = p["sex"]["data"]
    amostra = AMOSTRA if p["amostra"] == "sex" else ""
    sql = sex["tipo"] == "dica" and sex["banco"]["guia"] == 3
    p = {**p, "hashtags": "#sql #backend #dotnet" if sql else "#dotnet #csharp #backend"}
    f = {"tipo": "carrossel", "formato": sex["formato"], "data": data.isoformat(), "semana": n}
    if sex["tipo"] == "dica":
        t = sex["banco"]
        num = re.sub(r"\D", "", t["id"])
        f["saida"] = f"posts/{data:%Y-%m}/dica-{num}"
        f["slides"] = ([_slide(t["tema"], sub=f"{P}: subtítulo")] +
                       [_slide(item, num=f"{i}.") for i, item in enumerate(t["slides"], 1)] +
                       [_slide("Em resumo", blocos=[{"lista": [{"titulo": s} for s in t["slides"]]},
                                                    {"nota": "Salve para usar depois."}])])
        f["instagram"] = _junta(f"{P}: gancho do carrossel ({t['tema']}).", "Arrasta para ver. Salva para usar depois.",
                                amostra, p["hashtags"])
        f["linkedin"] = _junta(f"{P}: 2 ou 3 parágrafos curtos sobre {t['tema']}.", "No documento, uma ideia por página.",
                               p["hashtags"])
    elif sex["tipo"] == "venda":
        v = sex["banco"]
        num = re.sub(r"\D", "", v["id"])
        f["saida"] = f"posts/{data:%Y-%m}/venda-{num}"
        preco = {"preco": {"valor": "R$ 47", "rotulo": "pagamento único",
                           "detalhes": "PDF com os 5 guias, projetos .NET prontos para rodar e plano de 4 semanas."}}
        blocos_fim = [{"lista": [{"titulo": g, "extra": h} for g, h in GUIAS]}, preco]
        if p["fase"] == "lancamento":
            blocos_fim.append({"nota": f"{P}: cupom DEVRAIZ, R$ 37 até 18/12 (confirme as datas)"})
        f["slides"] = [_slide(f"{P}: título ({v['tema']})", sub=f"{P}: subtítulo"),
                       _slide("Dev !Raiz!", sub="5 guias práticos de C#, .NET e SQL para treinar com a IA desligada.",
                              blocos=blocos_fim)]
        f["instagram"] = _junta(f"{P}: texto de venda ({v['tema']}; {v['obs']}).", "O link está no perfil.", p["hashtags"])
        f["linkedin"] = _junta(f"{P}: 2 ou 3 parágrafos ({v['tema']}).",
                               SITE if p["fase"] != "sem-link" else "", p["hashtags"])
    else:
        fmt = sex["formato"]
        nome = {"humor-leve": "humor", "humor-com-licao": "humor", "bug-real": "bug-real",
                "dev-raiz-responde": "responde"}.get(fmt, fmt)
        f["saida"] = f"posts/{data:%Y-%m}/{nome}-{n:02d}"
        if fmt == "bug-real":
            f["slides"] = [_slide(f"{P}: título do caso", sub="Um caso comum em backend."),
                           _slide("Sintoma", num="1."), _slide("Investigação", num="2."),
                           _slide("Causa e correção", num="3 e 4."), _slide("Lição")]
            if sex.get("extra"):
                f["tema"] = sex["extra"]
        elif fmt == "dev-raiz-responde":
            f["pergunta_real"] = f"{P}: de onde veio a dúvida (comentário de AAAA-MM-DD, sem nome)"
            f["slides"] = [_slide(f"{P}: a pergunta"), _slide("Resposta")]
        else:
            f["slides"] = [_slide(f"{P}: a situação (ex.: O histórico do git numa sexta às 17h:)",
                                  blocos=[{"codigo": f"{P}: código ou terminal"}, {"destaque": f"{P}: o desfecho"}])]
        f["instagram"] = _junta(f"{P}: texto curto.", amostra, p["hashtags"])
        f["linkedin"] = _junta(f"{P}: texto curto com um pouco mais de contexto.", p["hashtags"])
    return f


def esqueleto(semana=None, forcar=False):
    p = plano(semana)
    pasta = p["pasta"]
    pasta.mkdir(parents=True, exist_ok=True)
    d = p["desafio"]
    sexta_id = p["sex"].get("id") or p["sex"]["formato"]
    sexta_bruto = ""
    if p["sex"].get("banco"):
        sexta_bruto = " | ".join(f"{k}: {v}" for k, v in p["sex"]["banco"].items())
    elif p["sex"].get("extra"):
        sexta_bruto = f"Observação da Fila: {p['sex']['extra']}"
    arquivos = [
        (f"seg-{d['id']}.yaml", f"Segunda {p['seg']['data']:%d/%m}: {d['id']} no formato {p['seg']['formato']}", d["bruto"], ficha_seg(p)),
        (f"qua-{d['id']}.yaml", f"Quarta {p['qua']['data']:%d/%m}: resposta do {d['id']} ({p['qua']['tipo']})", d["bruto"], ficha_qua(p)),
        (f"sex-{sexta_id}.yaml", f"Sexta {p['sex']['data']:%d/%m}: {sexta_id} ({p['sex']['formato']})", sexta_bruto or "-", ficha_sex(p)),
    ]
    feitos = []
    for nome, titulo, bruto, ficha in arquivos:
        caminho = pasta / nome
        if caminho.exists() and not forcar:
            print(f"já existe, não mexi: {caminho.relative_to(ROOT)} (use --forcar para recriar)")
            continue
        caminho.write_text(_cabecalho(titulo, bruto) + _yaml(ficha), encoding="utf-8")
        feitos.append(caminho)
    print(resumo(p))
    for c in feitos:
        texto = c.read_text(encoding="utf-8")
        print(f"criada: {c.relative_to(ROOT)} ({texto.split(chr(10) + chr(10), 1)[1].count(P)} PREENCHER)")
    return feitos
