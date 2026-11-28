"""Uso:
  python3 -m gerador <ficha.yaml>            gera a peça (PNG + .md, ou MP4s + capa + .md) e a prévia
  python3 -m gerador <ficha.yaml> --previa   só a prévia e as checagens (segundos)
  python3 -m gerador <ficha.yaml> --quadros 3,9,18.8   prévia com esses instantes (Reels)

Tipos: desafio (formatos a-d, parece-certo, pr, qual-usaria), resposta, reels-cronometro.
Sai com OK (código 0), REVISAR (1) ou ERRO NA FICHA (2). Olhe só o arquivo *-previa.jpg.
"""
import sys

import yaml

from .comum import ErroFicha


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    ficha_path = argv[0]
    so_previa = "--previa" in argv
    quadros = [float(x) for x in argv[argv.index("--quadros") + 1].split(",")] if "--quadros" in argv else None
    with open(ficha_path, encoding="utf-8") as f:
        ficha = yaml.safe_load(f)
    tipo = ficha.get("tipo")
    try:
        if tipo in ("desafio", "resposta"):
            from . import imagem as mod
        elif tipo == "reels-cronometro":
            from . import reels as mod
        else:
            raise ErroFicha("tipo: desafio, resposta ou reels-cronometro")
        r = mod.gerar(ficha_path, ficha, so_previa=so_previa, quadros=quadros)
    except ErroFicha as e:
        print(f"ERRO NA FICHA: {e}")
        return 2

    for k in ("png", "mp4", "md", "previa"):
        if r.get(k):
            print(f"{k}: {r[k]}")
    cs = r.get("csharp") or {}
    if cs:
        print(f"C#: {cs['status']}" + "".join(f"\n  {d}" for d in cs["detalhes"]))
    for p in r["problemas"]:
        print(f"PROBLEMA: {p}")
    ok = not r["problemas"] and cs.get("status") != "falhou"
    print("OK" if ok else "REVISAR")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
