"""Imagens 1080x1350: desafio de segunda (4 formatos) e resposta de quarta."""
import pathlib
import tempfile

import jinja2

from . import comum, csharp
from .comum import ErroFicha, esc, html_cs, marcar

FORMATOS = {
    "a-d": ("O que esse código imprime?", "Sem rodar. Sem perguntar pra IA.",
            "Comente só a letra. A resposta sai na quarta."),
    "parece-certo": ("Compila, roda e parece certo.", "O que está errado aqui?",
                     "Aponte o problema nos comentários. A resposta sai na quarta."),
    "pr": ("Você aprovaria esse PR?", None, "Aprova ou pede mudança? Comenta o porquê."),
    "qual-usaria": ("Qual você usaria?", "As duas compilam. Só uma eu colocaria em produção.",
                    "Comente A ou B e o porquê. Na quarta eu conto qual eu uso."),
}
LARGURA_UTIL = 1080 - 2 * 84 - 2 * 38 - 6      # largura do texto dentro da folha
LARGURA_CHAR = 0.602                              # DejaVu Sans Mono, em "em"


def _tam_codigo(linhas, maximo=31, minimo=24):
    maior = max((len(l) for l in linhas), default=1)
    return max(minimo, min(maximo, int(LARGURA_UTIL / (maior * LARGURA_CHAR))))


def _bloco_codigo(texto, destacar=(), notas=None, ling="csharp"):
    notas = {int(k): v for k, v in (notas or {}).items()}
    linhas = texto.rstrip("\n").split("\n")
    partes = []
    for i, l in enumerate(linhas, 1):
        h = html_cs(l, ling)
        partes.append(f'<span class="linha">{h}</span>' if i in destacar else h)
        if i in notas:
            partes.append(f'<span class="nota-linha">  {esc(notas[i])}</span>')
    return "\n".join(partes), linhas


def _bloco_diff(texto, ling="csharp"):
    partes, linhas = [], []
    for l in texto.rstrip("\n").split("\n"):
        marca, resto = (l[:2], l[2:]) if l[:2] in ("+ ", "- ") else ("  ", l[2:] if l.startswith("  ") else l)
        cls = {"+ ": "add", "- ": "del"}.get(marca, "ctx")
        partes.append(f'<span class="{cls}">{html_cs(resto, ling)}</span>')
        linhas.append("  " + resto)
    return "\n".join(partes), linhas


def contexto(ficha):
    tipo = ficha["tipo"]
    comum.exigir(ficha, "numero", "alt", "instagram", "linkedin")
    ctx = {"h1_px": 64, "opt_px": 40, "pr": None, "opcoes": None, "final": None}
    ling = ficha.get("linguagem", "csharp")
    problemas, textos_img = [], []
    if tipo == "desafio":
        fmt = ficha.get("formato", "a-d")
        if fmt not in FORMATOS:
            raise ErroFicha(f"formato '{fmt}': use {', '.join(FORMATOS)}")
        h1, sub, nota = FORMATOS[fmt]
        ctx["quadro"] = f"desafio da semana #{ficha['numero']}"
        ctx["h1"] = esc(ficha.get("titulo", h1))
        ctx["sub"] = marcar(ficha["sub"]) if ficha.get("sub") else (esc(sub) if sub else "")
        ctx["nota"] = esc(ficha.get("nota", nota))
        if fmt == "qual-usaria":
            comum.exigir(ficha, "codigo_a", "codigo_b")
            blocos, todas = [], []
            for rot, campo in (("A", "codigo_a"), ("B", "codigo_b")):
                h, ls = _bloco_codigo(ficha[campo], ling=ling)
                blocos.append({"rotulo": rot, "html": h})
                todas += ls
                problemas += comum.conferir_codigo(ls, 6, 48, f"código {rot}")
            ctx["blocos"], ctx["code_px"] = blocos, _tam_codigo(todas)
        elif fmt == "pr":
            comum.exigir(ficha, "codigo", "pr_titulo")
            h, ls = _bloco_diff(ficha["codigo"], ling)
            ctx["blocos"], ctx["code_px"] = [{"html": h}], _tam_codigo(ls)
            ctx["pr"] = f'<b>PR #{esc(ficha.get("pr_numero", 42))}</b>  {esc(ficha["pr_titulo"])}'
            problemas += comum.conferir_codigo(ls, 12, 48)
        else:
            comum.exigir(ficha, "codigo")
            h, ls = _bloco_codigo(ficha["codigo"], ling=ling)
            ctx["blocos"], ctx["code_px"] = [{"html": h}], _tam_codigo(ls)
            problemas += comum.conferir_codigo(ls, 12, 48)
        if fmt == "a-d":
            comum.exigir(ficha, "opcoes")
            ops = ficha["opcoes"]
            if sorted(ops) != ["A", "B", "C", "D"]:
                raise ErroFicha("opcoes: use as chaves A, B, C e D")
            ctx["opcoes"] = [(k, esc(ops[k])) for k in "ABCD"]
            maior = max(len(str(v)) for v in ops.values())
            ctx["opt_px"] = 40 if maior <= 12 else max(26, int(40 * 12 / maior))
            textos_img += [(f"opção {k}", v) for k, v in ops.items()]
    elif tipo == "resposta":
        comum.exigir(ficha, "resposta", "codigo")
        ctx["quadro"] = f"resposta do desafio #{ficha['numero']}"
        ctx["h1"] = f'Resposta: <span class="marcado">{esc(ficha["resposta"])}</span>'
        ctx["h1_px"] = 64 if len(str(ficha["resposta"])) <= 14 else 52
        ctx["sub"] = marcar(ficha.get("sub", ""))
        h, ls = _bloco_codigo(ficha["codigo"], ficha.get("destacar", []), ficha.get("notas"), ling)
        ctx["blocos"], ctx["code_px"] = [{"html": h}], _tam_codigo(ls, maximo=29)
        problemas += comum.conferir_codigo(ls + [f"  {v}" for v in (ficha.get("notas") or {}).values()], 12, 48)
        ctx["final"] = [marcar(p) for p in ficha.get("final", [])]
        ctx["nota"] = ""
    textos_img += [("título", ctx["h1"]), ("subtítulo", ctx.get("sub", ""))] + [("texto", t) for t in ficha.get("final", [])]
    return ctx, problemas, textos_img


def gerar(ficha_path, ficha, so_previa=False, **_):
    ctx, problemas, textos_img = contexto(ficha)
    problemas += comum.conferir_textos(ficha, ficha["tipo"], textos_img)
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(comum.MOLDES), autoescape=False)
    html = env.get_template("imagem.html.j2").render(**ctx)

    base = comum.saida_de(ficha_path, ficha)
    base.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="gerador-"))
    html_path = tmp / (base.name + ".html")
    html_path.write_text(html, encoding="utf-8")
    png = (tmp if so_previa else base.parent) / (base.name + ".png")

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = comum.abrir(p, 1080, 1350)
        pg.goto(html_path.as_uri())
        pg.wait_for_timeout(150)
        problemas += pg.evaluate(comum.JS_LAYOUT)
        pg.screenshot(path=str(png))
        br.close()

    previa = comum.folha_previa([png], str((tmp if so_previa else base.parent) / (base.name + "-previa.jpg")), largura=420)
    r = {"previa": previa, "problemas": problemas, "html": str(html_path)}
    if not so_previa:
        r["png"] = str(png)
        r["md"] = escrever_md(ficha_path, ficha, base)
        r["arquivos"] = {"imagens": [png.name], "alts": [ficha["alt"]], "pdf": None}
    r["csharp"] = csharp.conferir_ficha(ficha)
    return r


def escrever_md(ficha_path, ficha, base):
    rel = lambda p: pathlib.Path(p).resolve().relative_to(comum.ROOT).as_posix()
    texto = f"""---
formato: {ficha['tipo']}{' (' + ficha['formato'] + ')' if ficha.get('formato') else ''}
imagem: {base.name}.png
canais: [instagram, linkedin]
status: rascunho
ficha: {rel(ficha_path)}
---

# Instagram

{ficha['instagram'].strip()}

# LinkedIn

{ficha['linkedin'].strip()}

Texto alternativo da imagem: {ficha['alt'].strip()}
"""
    md = base.with_suffix(".md")
    md.write_text(texto, encoding="utf-8")
    return str(md)
