"""Uso:
  python3 -m gerador <ficha.yaml> [--previa]         uma peça (ou só a prévia e as checagens)
  python3 -m gerador semana <pasta> [--previa]       todas as fichas da pasta, em ordem de data:
        gera as peças, uma prévia única (<pasta>/previa-semana.jpg) e, sem --previa,
        o plano do Buffer (<pasta>/plano-buffer.json) com textos, horários e arquivos
  python3 -m gerador <ficha.yaml> --quadros 3,9,18.8 prévia do Reels nesses instantes
  python3 -m gerador plano [--semana N]              o que sai na semana (Fila) e as regras dela
  python3 -m gerador esqueleto [--semana N] [--forcar]  as 3 fichas pré-preenchidas pelo banco
  python3 -m gerador metricas <entrada.json>         checagem semanal: o que dá mais resultado
  python3 -m gerador trocar-desafio N M              troca o desafio entre as semanas N e M da Fila

Tipos: desafio (a-d, parece-certo, pr, qual-usaria), resposta, reels-cronometro e
carrossel (passo-a-passo, antes-e-depois, mito-ou-verdade, comparacao, anatomia, bug-real,
dev-raiz-responde, venda, humor-leve, humor-com-licao).
Sai com OK (0), REVISAR (1) ou ERRO NA FICHA (2). Olhe só as prévias (*.jpg).
"""
import json
import pathlib
import re
import sys

import yaml

from .comum import ROOT, ErroFicha

HORARIO = {"instagram": "19:00:00-03:00", "linkedin": "08:30:00-03:00"}


def _modulo(tipo):
    if tipo in ("desafio", "resposta"):
        from . import imagem as mod
    elif tipo == "reels-cronometro":
        from . import reels as mod
    elif tipo == "carrossel":
        from . import carrossel as mod
    else:
        raise ErroFicha("tipo: desafio, resposta, reels-cronometro ou carrossel")
    return mod


def gerar_um(ficha_path, so_previa=False, quadros=None):
    texto = pathlib.Path(ficha_path).read_text(encoding="utf-8")
    ficha = yaml.safe_load(texto)
    r = _modulo(ficha.get("tipo")).gerar(str(ficha_path), ficha, so_previa=so_previa, quadros=quadros)
    corpo = yaml.safe_dump(ficha, allow_unicode=True)     # sem os comentários da ficha
    if "PREENCHER" in corpo:
        r["problemas"].insert(0, f"a ficha ainda tem {corpo.count('PREENCHER')} PREENCHER")
    return ficha, r


def relatar(nome, r):
    cs = r.get("csharp") or {}
    ok = not r["problemas"] and cs.get("status") != "falhou"
    print(f"{'OK' if ok else 'REVISAR':8} {nome}")
    for p in r["problemas"]:
        print(f"         PROBLEMA: {p}")
    if cs and cs["status"] != "sem-checagem":
        print(f"         C#: {cs['status']}" + "".join(f" | {d}" for d in cs["detalhes"]))
    return ok


def _plano(ficha_path, ficha, r):
    """Um item do plano do Buffer: textos, horários e arquivos (caminhos a partir da raiz do repositório)."""
    data = str(ficha.get("data", ""))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data):
        return None
    pasta = pathlib.Path(r.get("md", "")).parent.resolve().relative_to(ROOT).as_posix()
    arq = r.get("arquivos", {})
    ig = {"dueAt": f"{data}T{HORARIO['instagram']}", "texto": ficha["instagram"].strip()}
    li = {"dueAt": f"{data}T{HORARIO['linkedin']}", "texto": ficha["linkedin"].strip()}
    if "video" in arq:
        ig.update(tipo="reel", assets=[{"video": f"{pasta}/{arq['video']}"}])
        li["asset"] = {"video": f"{pasta}/{arq['video_linkedin']}"}
    else:
        ig.update(tipo="post", assets=[{"imagem": f"{pasta}/{n}", "alt": a.strip()}
                                       for n, a in zip(arq["imagens"], arq["alts"])])
        if arq.get("pdf"):
            titulo = re.sub(r"[*!`]", "", str(ficha["slides"][0].get("titulo", ""))).replace("\n", " ")
            li["asset"] = {"documento": f"{pasta}/{arq['pdf']}", "titulo": ficha.get("titulo_pdf", titulo),
                           "capa": f"{pasta}/{arq['imagens'][0]}"}
        else:
            li["asset"] = {"imagem": f"{pasta}/{arq['imagens'][0]}", "alt": arq["alts"][0].strip()}
    return {"ficha": pathlib.Path(ficha_path).resolve().relative_to(ROOT).as_posix(), "data": data,
            "tipo": ficha["tipo"], "formato": ficha.get("formato"), "instagram": ig, "linkedin": li}


def semana(pasta, so_previa=False):
    from .comum import folha_previa
    pasta = pathlib.Path(pasta)
    fichas = sorted(pasta.glob("*.yaml"), key=lambda f: (str(yaml.safe_load(f.read_text(encoding="utf-8")).get("data", "")), f.name))
    if not fichas:
        print(f"nenhuma ficha em {pasta}")
        return 2
    tudo_ok, previas, plano = True, [], []
    for f in fichas:
        try:
            ficha, r = gerar_um(f, so_previa=so_previa)
        except ErroFicha as e:
            print(f"ERRO     {f.name}: {e}")
            tudo_ok = False
            continue
        tudo_ok &= relatar(f.name, r)
        previas.append(r["previa"])
        if not so_previa:
            item = _plano(f, ficha, r)
            if item:
                plano.append(item)
            else:
                print(f"         sem 'data' (AAAA-MM-DD): fora do plano do Buffer")
    if previas:
        _empilhar(previas, pasta / "previa-semana.jpg")
        print(f"prévia: {pasta / 'previa-semana.jpg'}")
    if not so_previa:
        (pasta / "plano-buffer.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"plano do Buffer: {pasta / 'plano-buffer.json'} ({len(plano)} posts por canal)")
    print("OK" if tudo_ok else "REVISAR")
    return 0 if tudo_ok else 1


def _empilhar(imagens, saida, largura=1500):
    """Uma prévia por linha, todas na mesma largura máxima, numa imagem só."""
    from PIL import Image
    ims = [Image.open(i).convert("RGB") for i in imagens]
    ims = [im.resize((min(largura, im.width), int(im.height * min(largura, im.width) / im.width))) for im in ims]
    W, H = max(im.width for im in ims), sum(im.height for im in ims) + 10 * (len(ims) - 1)
    S = Image.new("RGB", (W, H), (40, 44, 52))
    y = 0
    for im in ims:
        S.paste(im, (0, y))
        y += im.height + 10
    S.save(saida, quality=78)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    so_previa = "--previa" in argv
    if argv[0] in ("plano", "esqueleto"):
        from . import plano
        n = int(argv[argv.index("--semana") + 1]) if "--semana" in argv else None
        if argv[0] == "plano":
            print(plano.resumo(plano.plano(n)))
        else:
            plano.esqueleto(n, forcar="--forcar" in argv)
        return 0
    if argv[0] in ("metricas", "trocar-desafio"):
        from . import metricas
        return metricas.main(argv)
    if argv[0] == "semana":
        return semana(argv[1], so_previa)
    quadros = [float(x) for x in argv[argv.index("--quadros") + 1].split(",")] if "--quadros" in argv else None
    try:
        _ficha, r = gerar_um(argv[0], so_previa, quadros)
    except ErroFicha as e:
        print(f"ERRO NA FICHA: {e}")
        return 2
    for k in ("png", "pdf", "mp4", "md", "previa"):
        if r.get(k):
            print(f"{k}: {r[k]}")
    return 0 if relatar(pathlib.Path(argv[0]).name, r) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
