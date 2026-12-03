"""Carrossel e post de imagem única montados por blocos: dicas de sexta, venda, humor,
Bug real e Dev Raiz responde. Gera um PNG por slide, o PDF do LinkedIn (2+ slides) e o .md."""
import pathlib
import tempfile

import jinja2

from . import comum, csharp
from .comum import ErroFicha, esc, html_cs, marcar

FORMATOS = {   # formato: (nome no topo, mínimo e máximo de slides)
    "passo-a-passo": ("passo a passo", 3, 10),
    "antes-e-depois": ("antes e depois", 2, 10),
    "mito-ou-verdade": ("mito ou verdade", 2, 10),
    "comparacao": ("comparação", 2, 10),
    "anatomia": ("anatomia", 3, 10),
    "bug-real": ("bug real", 5, 7),
    "dev-raiz-responde": ("dev raiz responde", 1, 10),
    "venda": ("dev raiz", 1, 10),
    "humor-leve": ("humor de dev", 1, 3),
    "humor-com-licao": ("humor de dev", 1, 3),
}


def _codigo(b):
    linhas = b["codigo"].rstrip("\n").split("\n")
    dest, apag, circ = set(b.get("destacar", [])), set(b.get("apagar", [])), set(b.get("circular", []))
    notas = {int(k): v for k, v in (b.get("notas") or {}).items()}
    partes = []
    for i, l in enumerate(linhas, 1):
        ling = b.get("linguagem", "csharp")
        h = esc(l) if i in apag else html_cs(l, ling)
        if i in circ:
            ind = len(l) - len(l.lstrip(" "))
            h = " " * ind + f'<span class="circulado">{html_cs(l.lstrip(" "), ling)}</span>'
        if i in dest:
            h = f'<span class="linha">{h}</span>'
        if i in apag:
            h = f'<span class="apagado">{h}</span>'
        partes.append(h)
        if i in notas:
            partes.append(f'<span class="nota-linha">  {esc(notas[i])}</span>')
    maior = max(len(l) for l in linhas + [f"  {v}" for v in notas.values()])
    px = b.get("tamanho") or max(20, min(30, int((1080 - 168 - 64 - 6) / (maior * 0.602))))
    cab = ""
    if b.get("cabecalho"):
        esq, dir_ = (list(b["cabecalho"]) + [""])[:2]
        cab = f'<div class="cab"><b>{esc(esq)}</b><span>{esc(dir_)}</span></div>'
    cls = "folha escuro" if b.get("escuro") else "folha"
    return f'<div class="{cls}">{cab}<pre style="font-size:{px}px">' + "\n".join(partes) + "</pre></div>", linhas


def _bloco(b, problemas, textos):
    """Converte um bloco da ficha em HTML. Devolve (html, colado)."""
    if "codigo" in b:
        h, ls = _codigo(b)
        problemas += comum.conferir_codigo(ls, 14, 52)
        return h
    if "texto" in b:
        ps = b["texto"] if isinstance(b["texto"], list) else [b["texto"]]
        textos += ps
        st = f' style="font-size:{b["tamanho"]}px"' if b.get("tamanho") else ""
        return f'<div class="texto"{st}>' + "".join(f"<p>{marcar(p)}</p>" for p in ps) + "</div>"
    if "nota" in b:
        textos.append(b["nota"])
        return f'<p class="nota">{marcar(b["nota"])}</p>'
    if "rotulo" in b:
        return f'<p class="rotulo">{marcar(b["rotulo"])}</p>'
    if "pequena" in b:
        return f'<p class="pequena">{marcar(b["pequena"])}</p>'
    if "destaque" in b:
        textos.append(b["destaque"])
        st = f' style="font-size:{b["tamanho"]}px"' if b.get("tamanho") else ""
        return f'<p class="destaque"{st}>{marcar(b["destaque"])}</p>'
    if "tabela" in b:
        return '<div class="tabela">' + "".join(f"<div><b>{esc(t)}</b><span>{marcar(d)}</span></div>"
                                                for t, d in b["tabela"]) + "</div>"
    if "lista" in b:
        out = []
        for i, it in enumerate(b["lista"], 1):
            it = it if isinstance(it, dict) else {"titulo": it}
            n = f'<span class="n">{i}</span>' if b.get("numeros", True) else ""
            d = f'<div class="d">{marcar(it["texto"])}</div>' if it.get("texto") else ""
            x = f'<span class="x">{esc(it["extra"])}</span>' if it.get("extra") else ""
            out.append(f'<div class="item">{n}<div class="corpo"><div class="t">{marcar(it["titulo"])}</div>{d}</div>{x}</div>')
            textos.append(it["titulo"])
        return '<div class="lista">' + "".join(out) + "</div>"
    if "colunas" in b:
        out = []
        for c in b["colunas"]:
            corpo = "".join(f"<p>{marcar(l)}</p>" for l in c.get("linhas", []))
            if c.get("codigo"):
                corpo += "<pre>" + "\n".join(html_cs(l) for l in c["codigo"].rstrip("\n").split("\n")) + "</pre>"
                problemas += comum.conferir_codigo(c["codigo"].rstrip("\n").split("\n"), 10, 26, f"coluna {c.get('titulo', '')}")
            cls = "coluna vermelha" if c.get("vermelha") else "coluna"
            out.append(f'<div class="{cls}"><h3>{esc(c.get("titulo", ""))}</h3>{corpo}</div>')
        return f'<div class="colunas" style="grid-template-columns:repeat({len(out)},minmax(0,1fr))">' + "".join(out) + "</div>"
    if "selos" in b:
        out = []
        for s in b["selos"]:
            s = s if isinstance(s, dict) else {"texto": s}
            out.append(f'<span class="selo{" alerta" if s.get("alerta") else ""}">{esc(s["texto"])}</span>')
        return '<div class="selos">' + "".join(out) + "</div>"
    if "preco" in b:
        p = b["preco"]
        return (f'<div class="preco"><div class="valor">{esc(p.get("valor", "R$ 47"))}<small>{esc(p.get("rotulo", "pagamento único"))}</small></div>'
                f'<div class="det">{marcar(p.get("detalhes", ""))}</div></div>')
    raise ErroFicha(f"bloco desconhecido: {sorted(b)} (use codigo, texto, nota, rotulo, pequena, destaque, tabela, lista, colunas, selos ou preco)")


def montar(ficha):
    comum.exigir(ficha, "formato", "slides", "instagram", "linkedin")
    fmt = ficha["formato"]
    if fmt not in FORMATOS:
        raise ErroFicha(f"formato '{fmt}': use {', '.join(FORMATOS)}")
    nome, mn, mx = FORMATOS[fmt]
    slides = ficha["slides"]
    problemas, textos_img = [], []
    if not mn <= len(slides) <= mx:
        problemas.append(f"{fmt}: {len(slides)} slides (o formato pede de {mn} a {mx})")
    if fmt == "dev-raiz-responde" and not ficha.get("pergunta_real"):
        raise ErroFicha("dev-raiz-responde: informe 'pergunta_real' (de onde veio a dúvida). Nunca inventar a pergunta.")
    paginas = []
    for i, s in enumerate(slides, 1):
        comum.exigir(s, "alt")
        textos = [s.get("titulo", ""), s.get("sub", "")]
        blocos = [{"html": _bloco(b, problemas, textos), "colado": b.get("colado", False)} for b in s.get("blocos", [])]
        textos_img += [(f"slide {i}", t) for t in textos if t]
        tit = str(s.get("titulo", ""))
        ctx = {
            "quadro": nome + (f" · {i}/{len(slides)}" if len(slides) > 1 else ""),
            "titulo": marcar(tit).replace("\n", "<br>"), "num": esc(s["num"]) if s.get("num") else "",
            "sub": marcar(s["sub"]) if s.get("sub") else "",
            "h1_px": s.get("titulo_px") or (58 if len(tit) <= 42 else 52),
            "blocos": blocos, "ncol": 2,
            "tabela_px": s.get("tabela_px", 410),
            "rodape": "arraste →" if i < len(slides) else "C#, .NET e SQL",
        }
        paginas.append((ctx, s["alt"]))
    return paginas, problemas, textos_img


def gerar(ficha_path, ficha, so_previa=False, **_):
    paginas, problemas, textos_img = montar(ficha)
    problemas += comum.conferir_textos(ficha, "carrossel", textos_img)
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(comum.MOLDES), autoescape=False)
    tpl = env.get_template("slide.html.j2")
    base = comum.saida_de(ficha_path, ficha)
    base.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="carrossel-"))
    destino = tmp if so_previa else base.parent
    unico = len(paginas) == 1
    pngs = []
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, pg = comum.abrir(p, 1080, 1350)
        for i, (ctx, _alt) in enumerate(paginas, 1):
            h = tmp / f"{base.name}-{i}.html"
            h.write_text(tpl.render(**ctx), encoding="utf-8")
            pg.goto(h.as_uri())
            pg.wait_for_timeout(120)
            for prob in pg.evaluate(comum.JS_LAYOUT):
                problemas.append(f"slide {i}: {prob}")
            png = destino / (f"{base.name}.png" if unico else f"{base.name}-{i}.png")
            pg.screenshot(path=str(png))
            pngs.append(png)
        br.close()
    previa = comum.folha_previa(pngs, str(destino / f"{base.name}-previa.jpg"), largura=300 if len(pngs) > 1 else 420,
                                rotulos=[f"{i}/{len(pngs)}" for i in range(1, len(pngs) + 1)] if len(pngs) > 1 else None)
    r = {"previa": previa, "problemas": list(dict.fromkeys(problemas)), "csharp": csharp.conferir_ficha(ficha)}
    if so_previa:
        return r
    r["png"] = ", ".join(str(p) for p in pngs)
    if not unico:
        import img2pdf
        pdf = base.parent / f"{base.name}.pdf"
        pdf.write_bytes(img2pdf.convert([str(p) for p in pngs]))
        r["pdf"] = str(pdf)
    r["md"] = escrever_md(ficha_path, ficha, base, [a for _, a in paginas], pngs)
    r["arquivos"] = {"imagens": [pathlib.Path(p).name for p in pngs], "alts": [a for _, a in paginas],
                     "pdf": f"{base.name}.pdf" if not unico else None}
    return r


def escrever_md(ficha_path, ficha, base, alts, pngs):
    rel = pathlib.Path(ficha_path).resolve().relative_to(comum.ROOT).as_posix()
    alt_txt = "\n".join(f"- {pathlib.Path(p).name}: {a.strip()}" for p, a in zip(pngs, alts))
    md = base.with_suffix(".md")
    md.write_text(f"""---
formato: {ficha['formato']}
imagens: [{', '.join(pathlib.Path(p).name for p in pngs)}]
{'pdf_linkedin: ' + base.name + '.pdf' + chr(10) if len(pngs) > 1 else ''}canais: [instagram, linkedin]
status: rascunho
ficha: {rel}
---

# Instagram

{ficha['instagram'].strip()}

# LinkedIn

{ficha['linkedin'].strip()}

# Texto alternativo

{alt_txt}
""", encoding="utf-8")
    return str(md)
