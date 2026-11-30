"""Reels "cronômetro do bug": ficha -> bloco de conteúdo do modelo -> MP4 do Instagram e do LinkedIn."""
import importlib.util
import json
import pathlib
import re
import tempfile

from . import comum, csharp
from .comum import ErroFicha, tokens_cs

MODELO = comum.ROOT / "posts" / "modelos" / "reels-cronometro.html"
INICIO, FIM = "// ===== Conteúdo do Reels", "// ===== fim do conteúdo ====="
TEMPOS_LEGENDA = [(1.0, 6.6), (7.9, 9.7), (9.9, 13.0), (13.1, 16.4), (16.6, 19.6)]
QUADROS_PREVIA = [3.0, 8.5, 11.5, 14.0, 18.8, 21.0]
PADRAO = {
    "titulo": "Compilou, rodou\ne mentiu.",
    "sub": ["Ache o bug antes do cronômetro.", "E você, achou antes?"],
    "arquivo": "Program.cs", "origem": "gerado com IA", "comando": "dotnet run",
    "chamada": {
        "instagram": "Comenta *AMOSTRA* que eu te mando no direct o método em 5 passos para achar bugs assim.",
        "linkedin": "Quanto tempo você levou para achar? Conta nos comentários.",
    },
}


def _destaque(texto, classe):
    t = comum.esc(texto)
    return re.sub(r"\*([^*]+)\*", rf'<span class="{classe}">\1</span>', t)


def _codigo_tokens(codigo):
    linhas, linha_bug = [], None
    for i, l in enumerate(codigo.rstrip("\n").split("\n")):
        toks = []
        for k, parte in enumerate(re.split(r"\[\[|\]\]", l)):
            if not parte:
                continue
            if k % 2 == 1:
                toks.append(["x", parte])
                linha_bug = i
            else:
                toks += [list(t) for t in tokens_cs(parte)]
        linhas.append(toks)
    if linha_bug is None:
        raise ErroFicha("codigo: marque a expressão com o bug entre [[ e ]]")
    return linhas, linha_bug


def bloco(ficha):
    f = {**PADRAO, **{k: v for k, v in ficha.items() if v is not None}}
    comum.exigir(f, "codigo", "correcao", "saida_errada", "saida_certa", "watch", "legendas", "instagram", "linkedin")
    if len(f["legendas"]) != 5:
        raise ErroFicha("legendas: são 5 frases (código, saída errada, breakpoint, explicação, correção)")
    linhas, linha_bug = _codigo_tokens(f["codigo"])
    titulo = comum.esc(f["titulo"]).replace("\n", "<br>")
    leg = [[a, b, _destaque(t, "mt")] for (a, b), t in zip(TEMPOS_LEGENDA, f["legendas"])]
    chamada = {k: _destaque(v, "x").replace('<span class="x">', "<b>").replace("</span>", "</b>")
               for k, v in f["chamada"].items()}
    j = lambda v: json.dumps(v, ensure_ascii=False)
    js = f"""{INICIO}: gerado por gerador/reels.py a partir da ficha =====
const TITULO = {j(titulo)};
const SUB = {j(f["sub"])};
const ARQUIVO = {j([f["arquivo"], f["origem"]])};
const COMANDO = {j(f["comando"])};
const SAIDA_ERRADA = {j(_destaque(f["saida_errada"], "ruim"))};
const SAIDA_CERTA = {j(_destaque(f["saida_certa"], "bom") + '<span class="ok">certo</span>')};
const WATCH = {j(_destaque(f["watch"], "w").replace('<span class="w">', "<b>").replace("</span>", "</b>"))};
const CHAMADA = {j(chamada)};
const CODIGO = {j(linhas)};
const LINHA_BUG = {linha_bug};
const FIX = {j(f["correcao"])};
const LEGENDAS = {j(leg)};
"""
    return js, f, linhas


def html_da_ficha(ficha):
    js, f, linhas = bloco(ficha)
    modelo = MODELO.read_text(encoding="utf-8")
    a, b = modelo.index(INICIO), modelo.index(FIM)
    t_const = re.search(r"const T = \{.*?\};", modelo[a:b], re.S).group(0)
    return modelo[:a] + js + t_const + "\n" + modelo[b:], f, linhas


def _script(nome):
    spec = importlib.util.spec_from_file_location(nome, comum.ROOT / "scripts" / f"{nome}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


JS_REELS = """() => {
  const out = [];
  const h1 = document.querySelector('h1'); if (h1.getBoundingClientRect().height > 190) out.push('título em mais de 2 linhas');
  const c = document.getElementById('codigo'); if (c.scrollWidth > c.clientWidth + 1) out.push('código passa da largura do editor');
  const l = document.getElementById('legenda'); if (l.textContent && l.getBoundingClientRect().height > 150) out.push('legenda em mais de 2 linhas: ' + l.textContent.slice(0, 40));
  const t = document.getElementById('terminal'); if (t.scrollWidth > t.clientWidth + 1) out.push('saída do terminal passa da largura');
  const fim = document.getElementById('fim'); if (fim.style.display !== 'none' && fim.scrollHeight > fim.clientHeight + 1) out.push('tela final não cabe');
  return out;
}"""


def gerar(ficha_path, ficha, so_previa=False, quadros=None, **_):
    html, f, linhas = html_da_ficha(ficha)
    planas = [l.replace("[[", "").replace("]]", "") for l in f["codigo"].rstrip("\n").split("\n")]
    com_fix = [l.replace("[[", f["correcao"]).replace("]]", "") for l in f["codigo"].rstrip("\n").split("\n")]
    problemas = comum.conferir_codigo(planas, 6, 40) + comum.conferir_codigo(com_fix, 6, 40, "código corrigido")
    textos_img = [("título", f["titulo"])] + [(f"legenda {i}", t) for i, t in enumerate(f["legendas"], 1)]
    problemas += comum.conferir_textos(f, "reels", textos_img)

    base = comum.saida_de(ficha_path, ficha)
    base.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="reels-"))
    html_path = tmp / (base.name + ".html")
    html_path.write_text(html, encoding="utf-8")

    from playwright.sync_api import sync_playwright
    tempos = quadros or QUADROS_PREVIA
    imgs = []
    with sync_playwright() as p:
        br, pg = comum.abrir(p, 1080, 1920)
        for canal in ("instagram", "linkedin"):
            pg.goto(html_path.as_uri() + f"?canal={canal}")
            pg.wait_for_timeout(200)
            for t in (tempos if canal == "instagram" else [21.0]):
                pg.evaluate(f"render({t})")
                for prob in pg.evaluate(JS_REELS):
                    problemas.append(f"{canal} {t}s: {prob}")
                out = tmp / f"q-{canal}-{t:05.2f}.png"
                pg.screenshot(path=str(out))
                imgs.append((out, f"{t}s" if canal == "instagram" else "LinkedIn"))
        br.close()
    destino = tmp if so_previa else base.parent
    previa = comum.folha_previa([i for i, _ in imgs], str(destino / (base.name + "-previa.jpg")), largura=220,
                                rotulos=[r for _, r in imgs])
    r = {"previa": previa, "problemas": list(dict.fromkeys(problemas)), "html": str(html_path),
         "csharp": csharp.conferir_ficha(ficha)}
    if so_previa:
        return r

    filmar, som = _script("filmar_reels"), _script("som_reels")
    for canal, sufixo in (("instagram", ""), ("linkedin", "-linkedin")):
        mudo = tmp / f"mudo-{canal}.mp4"
        url = f"{html_path}?canal={canal}"
        filmar.filmar(url, str(mudo), 20.5, 4.5)
        som.main(url, str(mudo), str(base.parent / f"{base.name}{sufixo}.mp4"))
    capa = base.parent / f"{base.name}-capa.png"
    if (tmp / "q-instagram-18.80.png").exists():
        capa.write_bytes((tmp / "q-instagram-18.80.png").read_bytes())
    r["mp4"] = str(base.parent / f"{base.name}.mp4")
    r["md"] = escrever_md(ficha_path, f, base)
    r["arquivos"] = {"video": f"{base.name}.mp4", "video_linkedin": f"{base.name}-linkedin.mp4",
                     "capa": f"{base.name}-capa.png"}
    return r


def escrever_md(ficha_path, f, base):
    rel = pathlib.Path(ficha_path).resolve().relative_to(comum.ROOT).as_posix()
    md = base.with_suffix(".md")
    md.write_text(f"""---
formato: reels-cronometro
video: {base.name}.mp4
video_linkedin: {base.name}-linkedin.mp4
capa: {base.name}-capa.png
canais: [instagram, linkedin]
status: rascunho
ficha: {rel}
---

# Instagram

{f['instagram'].strip()}

# LinkedIn

{f['linkedin'].strip()}
""", encoding="utf-8")
    return str(md)
