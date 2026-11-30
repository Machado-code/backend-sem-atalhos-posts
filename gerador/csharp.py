"""Confere o C# das fichas: compila, roda e compara a saída com o que o post afirma.

Uso:
  python3 -m gerador.csharp <ficha.yaml ou pasta> [...]

Na ficha:
  csharp:
    saida: "Aprovação: 0%"                      # o que o programa imprime
  # ou
  csharp:
    excecao: InvalidOperationException          # o programa deve lançar esta exceção
  # ou várias checagens, com o programa explícito
  csharp:
    - {nome: versão A, programa: "...", saida: "False"}
  csharp: false                                 # sem checagem (diga o motivo em 'csharp_motivo')

Sem `programa`, usa o código da ficha (no PR, a versão nova; no Reels, a errada e a corrigida).
Roda com cultura pt-BR. Precisa do .NET SDK (8 ou mais novo); sem ele, as checagens ficam
"puladas" e o comando sai com código 2. Só depende de PyYAML.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net{major}.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>disable</Nullable>
    <InvariantGlobalization>false</InvariantGlobalization>
  </PropertyGroup>
</Project>
"""


def _limpo(t):
    """Tira marcação (*destaque* e tags) para comparar com a saída real do programa."""
    t = re.sub(r"\*([^*]+)\*", r"\1", str(t))
    return re.sub(r"<[^>]+>", "", t).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


def programa_padrao(ficha):
    tipo, fmt = ficha.get("tipo"), ficha.get("formato")
    if tipo == "desafio" and fmt == "pr":
        linhas = [l[2:] if l[:2] in ("+ ", "  ") else l for l in ficha["codigo"].split("\n") if not l.startswith("- ")]
        return "\n".join(linhas)
    if tipo == "desafio" and fmt == "qual-usaria":
        return None
    if tipo == "reels-cronometro":
        return ficha["codigo"].replace("[[", "").replace("]]", "")
    return ficha.get("codigo")


def checagens(ficha):
    """Lista de dicts {nome, programa, saida|excecao}. [] se a ficha não pede checagem."""
    c = ficha.get("csharp")
    if not c:
        return []
    if ficha.get("tipo") == "reels-cronometro" and c is True:
        cod = ficha["codigo"]
        errado = cod.replace("[[", "").replace("]]", "")
        certo = cod.replace("[[", ficha["correcao"]).replace("]]", "") if ficha.get("correcao") else None
        out = [{"nome": "código do Reels", "programa": errado, "saida": _limpo(ficha["saida_errada"])}]
        if certo:
            out.append({"nome": "código corrigido", "programa": certo, "saida": _limpo(ficha["saida_certa"])})
        return out
    itens = c if isinstance(c, list) else [c]
    out = []
    for i, it in enumerate(itens, 1):
        prog = it.get("programa") or programa_padrao(ficha)
        if not prog:
            raise ValueError("csharp: informe 'programa' (formato sem programa padrão)")
        out.append({"nome": it.get("nome", f"checagem {i}"), "programa": prog,
                    "saida": it.get("saida"), "excecao": it.get("excecao")})
    return out


def _dotnet_major():
    if not shutil.which("dotnet"):
        return None
    try:
        v = subprocess.run(["dotnet", "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
        return int(v.split(".")[0])
    except Exception:
        return None


def rodar(programa, major):
    d = pathlib.Path(tempfile.mkdtemp(prefix="cs-"))
    (d / "Desafio.csproj").write_text(CSPROJ.format(major=major))
    (d / "Program.cs").write_text(programa, encoding="utf-8")
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1",
               LANG="pt_BR.UTF-8", LC_ALL="pt_BR.UTF-8")
    # Compila e roda separado, para avisos do build não se misturarem com a saída do programa.
    b = subprocess.run(["dotnet", "build", str(d), "-c", "Release", "-nologo", "-v", "q", "-o", str(d / "out")],
                       capture_output=True, text=True, timeout=300, env=env)
    if b.returncode != 0:
        return b.returncode, "", b.stdout + b.stderr
    r = subprocess.run(["dotnet", str(d / "out" / "Desafio.dll")], capture_output=True, text=True, timeout=60, env=env)
    return r.returncode, r.stdout.replace("\r\n", "\n").strip(), r.stderr


def conferir_ficha(ficha, major=None):
    """{'status': 'ok'|'falhou'|'pulado'|'sem-checagem', 'detalhes': [...]}"""
    try:
        cks = checagens(ficha)
    except ValueError as e:
        return {"status": "falhou", "detalhes": [str(e)]}
    if not cks:
        motivo = ficha.get("csharp_motivo", "a ficha não pede checagem")
        return {"status": "sem-checagem", "detalhes": [motivo]}
    major = major or _dotnet_major()
    if not major:
        return {"status": "pulado", "detalhes": ["dotnet não instalado aqui; roda no GitHub Actions do PR"]}
    det, ok = [], True
    for ck in cks:
        code, out, err = rodar(ck["programa"], major)
        if ck.get("excecao"):
            passou = code != 0 and ck["excecao"] in err
            det.append(f"{ck['nome']}: {'lançou ' + ck['excecao'] if passou else 'esperava ' + ck['excecao'] + ', veio código ' + str(code) + ' e saída ' + repr(out)}")
        else:
            esperado = str(ck.get("saida", "")).strip()
            passou = code == 0 and out == esperado
            if code != 0 and "error CS" in err:
                erro = next((l for l in err.split("\n") if "error CS" in l), "erro de compilação")
                det.append(f"{ck['nome']}: não compilou ({erro.strip()[-160:]})")
            else:
                det.append(f"{ck['nome']}: {'imprime ' + repr(out) if passou else 'esperava ' + repr(esperado) + ', imprimiu ' + repr(out)}")
        ok = ok and passou
    return {"status": "ok" if ok else "falhou", "detalhes": det}


def _fichas(caminhos):
    for c in caminhos:
        p = pathlib.Path(c)
        if p.is_dir():
            yield from sorted(p.rglob("*.yaml"))
        else:
            yield p


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    major = _dotnet_major()
    falhou, pulado = False, False
    for f in _fichas(argv):
        ficha = yaml.safe_load(f.read_text(encoding="utf-8"))
        r = conferir_ficha(ficha, major)
        print(f"{r['status'].upper():13} {f}")
        for d in r["detalhes"]:
            print(f"              {d}")
        falhou |= r["status"] == "falhou"
        pulado |= r["status"] == "pulado"
    if falhou:
        return 1
    return 2 if pulado else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
