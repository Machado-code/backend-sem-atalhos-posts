"""Peças comuns: caminhos, realce de C#, marcação de texto, regras do projeto, navegador e prévia."""
import html
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MOLDES = pathlib.Path(__file__).resolve().parent / "moldes"


class ErroFicha(Exception):
    """Ficha mal preenchida (campo faltando, valor inválido)."""


def exigir(ficha, *campos):
    faltam = [c for c in campos if ficha.get(c) in (None, "", [])]
    if faltam:
        raise ErroFicha("faltam os campos: " + ", ".join(faltam))


def saida_de(ficha_path, ficha):
    """Caminho base da saída, sem extensão. Padrão: mesmo nome da ficha, na pasta da ficha."""
    if ficha.get("saida"):
        p = pathlib.Path(ficha["saida"])
        return p if p.is_absolute() else ROOT / p
    fp = pathlib.Path(ficha_path).resolve()
    return fp.with_suffix("")


# ---------------------------------------------------------------- texto
def esc(t):
    return html.escape(str(t), quote=False)


def marcar(texto, classe="marcado"):
    """*palavra* vira marca-texto, !palavra! fica em vermelho e `codigo` vira <code>. Escapa o resto."""
    t = esc(texto)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*([^*]+)\*", rf'<span class="{classe}">\1</span>', t)
    t = re.sub(r"!([^!\s][^!]*)!", r'<span class="vermelho">\1</span>', t)
    return t


# ---------------------------------------------------------------- C#: realce
PALAVRAS = set("""abstract as async await base bool break byte case catch char checked class const continue
decimal default delegate do double else enum event explicit extern false finally fixed float for foreach
from get goto if implicit in init int interface internal is let lock long namespace new null object operator
out override params private protected public readonly record ref return sbyte sealed select set short sizeof
stackalloc static string struct switch this throw true try typeof uint ulong unchecked unsafe ushort using
var virtual void volatile where while yield""".split())

_TOKEN = re.compile(r"""
    (?P<c>//.*$)
  | (?P<s>\$?@?"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)')
  | (?P<n>\b\d+(?:\.\d+)?[mMdDfFlLuU]?\b)
  | (?P<w>\b[A-Za-z_][A-Za-z0-9_]*\b)
  | (?P<o>.)
""", re.X)


def tokens_cs(linha):
    """Divide uma linha de C# em [(classe, texto)]: k palavra-chave, t tipo/método (PascalCase),
    n número, s texto entre aspas, c comentário, '' resto."""
    out = []
    for m in _TOKEN.finditer(linha):
        tipo = m.lastgroup
        txt = m.group(0)
        if tipo == "w":
            cls = "k" if txt in PALAVRAS else ("t" if txt[0].isupper() else "")
        elif tipo == "o":
            cls = ""
        else:
            cls = tipo
        if out and out[-1][0] == cls == "":
            out[-1] = ("", out[-1][1] + txt)
        else:
            out.append((cls, txt))
    return out


SQL_PALAVRAS = set("""ADD ALL ALTER AND AS ASC BETWEEN BY CASE CREATE DELETE DESC DISTINCT DROP ELSE END EXISTS
FROM FULL GROUP HAVING IN INDEX INNER INSERT INTO IS JOIN KEY LEFT LIKE LIMIT NOT NULL OFFSET ON OR ORDER OUTER
PRIMARY REFERENCES RIGHT SELECT SET TABLE THEN UNION UNIQUE UPDATE VALUES WHEN WHERE WITH""".split())

_TOKEN_SQL = re.compile(r"""
    (?P<c>--.*$)
  | (?P<s>'(?:[^']|'')*')
  | (?P<n>\b\d+(?:\.\d+)?\b)
  | (?P<w>\b[A-Za-z_][A-Za-z0-9_]*\b)
  | (?P<o>.)
""", re.X)


def tokens_sql(linha):
    out = []
    for m in _TOKEN_SQL.finditer(linha):
        tipo, txt = m.lastgroup, m.group(0)
        if tipo == "w":
            cls = "k" if txt.upper() in SQL_PALAVRAS else ("t" if txt.isupper() else "")
        elif tipo == "o":
            cls = ""
        else:
            cls = tipo
        if out and out[-1][0] == cls == "":
            out[-1] = ("", out[-1][1] + txt)
        else:
            out.append((cls, txt))
    return out


def html_cs(linha, linguagem="csharp"):
    """Linha de código com realce. linguagem: csharp (padrão), sql ou text (sem realce)."""
    if linguagem == "text":
        return esc(linha)
    toks = tokens_sql(linha) if linguagem == "sql" else tokens_cs(linha)
    return "".join(f'<span class="{c}">{esc(t)}</span>' if c else esc(t) for c, t in toks)


# ---------------------------------------------------------------- regras do projeto
# Saem do PROJETO.md e do banco de pautas do Sem Atalhos (não da Vorinn).
PROMESSA = re.compile(r"emprego garantido|vaga garantida|garant\w* (a |uma |sua )?vaga|sal[áa]rio de|"
                      r"ganhe r\$|ganhar r\$|contratad[oa] em \d|seja contratad", re.I)


def conferir_textos(ficha, tipo, imagem_textos):
    """Devolve a lista de problemas de texto (regras do projeto)."""
    p = []
    ig, li = ficha.get("instagram", "") or "", ficha.get("linkedin", "") or ""
    for canal, t in (("instagram", ig), ("linkedin", li)):
        n = len(re.findall(r"(?<!\w)#\w+", t))
        if n > 3:
            p.append(f"{canal}: {n} hashtags (máximo 3)")
        if PROMESSA.search(t):
            p.append(f"{canal}: promessa de emprego ou salário ('{PROMESSA.search(t).group(0)}')")
    if re.search(r"link na bio", li, re.I):
        p.append("linkedin: 'link na bio' não existe no LinkedIn (o link vai no texto, quando a fase permitir)")
    if re.search(r"\bamostra\b", li, re.I) and re.search(r"coment", li, re.I):
        p.append("linkedin: a chamada AMOSTRA é só no Instagram (lá não há automação)")
    amostra = re.search(r"comente amostra|comenta amostra", ig, re.I)
    if tipo == "desafio" and amostra:
        p.append("instagram: a chamada AMOSTRA nunca vai no post de segunda")
    if ficha.get("formato") == "venda" and amostra:
        p.append("instagram: no post de venda a chamada é a de compra; a AMOSTRA vai na quarta")
    if ficha.get("formato") == "bug-real":
        tudo = " ".join([ig, li] + [str(t) for _, t in imagem_textos])
        if re.search(r"aconteceu comigo|comigo|na minha empresa|no meu trabalho|no meu emprego", tudo, re.I):
            p.append("bug real: contar como cenário ('um caso comum'), nunca como algo que aconteceu com o Matheus")
    semana = ficha.get("semana")
    link = re.compile(r"sematalhos\.dev\.br|kiwify|pay\.", re.I)
    if semana and int(semana) <= 2:
        for canal, t in (("instagram", ig), ("linkedin", li)):
            if link.search(t):
                p.append(f"{canal}: semanas 1 e 2 não têm link no post (o link fica só no perfil)")
    if semana and 3 <= int(semana) <= 4 and tipo in ("resposta", "reels"):
        for canal, t in (("instagram", ig), ("linkedin", li)):
            if not re.search(r"guia \d", t, re.I):
                p.append(f"{canal}: semanas 3 e 4 terminam a resposta com 'Esse é um dos detalhes que o Guia N treina' e o link")
    for onde, t in imagem_textos:
        if re.search(r"matheus", str(t), re.I):
            p.append(f"{onde}: o nome do Matheus não aparece nas imagens da marca")
        if PROMESSA.search(str(t)):
            p.append(f"{onde}: promessa de emprego ou salário")
    return p


def conferir_codigo(linhas, max_linhas, max_largura, onde="código"):
    p = []
    if len(linhas) > max_linhas:
        p.append(f"{onde}: {len(linhas)} linhas (máximo {max_linhas})")
    for i, l in enumerate(linhas, 1):
        if len(l) > max_largura:
            p.append(f"{onde}: linha {i} com {len(l)} caracteres (máximo {max_largura})")
    return p


# ---------------------------------------------------------------- navegador
def abrir(p, largura, altura):
    exe = os.environ.get("CHROME_PATH") or ("/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None)
    args = ["--no-sandbox", "--allow-file-access-from-files"]
    br = p.chromium.launch(executable_path=exe, args=args) if exe else p.chromium.launch(args=args)
    pg = br.new_page(viewport={"width": largura, "height": altura}, device_scale_factor=1)
    return br, pg


# Confere, no HTML já aberto, se algo saiu da folha ou encostou no rodapé.
JS_LAYOUT = """() => {
  const out = [];
  const W = document.body.clientWidth, margem = 60;
  document.querySelectorAll('.folha, .opt, .bloco').forEach((el, i) => {
    if (el.scrollWidth > el.clientWidth + 1) out.push(`código passa da largura do quadro (${el.className.split(' ')[0]} ${i + 1})`);
  });
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width && r.right > W - margem + 24) out.push(`'${(el.textContent || el.className).trim().slice(0, 30)}' passa da margem direita`);
  });
  const rod = document.querySelector('.rodape');
  if (rod) {
    const topo = rod.getBoundingClientRect().top;
    let fundo = 0;
    document.querySelectorAll('body > *:not(.rodape)').forEach(el => { fundo = Math.max(fundo, el.getBoundingClientRect().bottom); });
    if (fundo > topo - 24) out.push(`o conteúdo encosta no rodapé (sobram ${Math.round(topo - fundo)} px)`);
  }
  return [...new Set(out)].slice(0, 8);
}"""


# ---------------------------------------------------------------- prévia
def folha_previa(imagens, saida, largura=300, rotulos=None):
    """Junta as imagens lado a lado numa folha pequena, para conferir gastando pouco."""
    from PIL import Image, ImageDraw
    ims = [Image.open(i).convert("RGB") for i in imagens]
    alt = int(ims[0].height * largura / ims[0].width)
    folha = Image.new("RGB", (len(ims) * (largura + 8) - 8, alt + (24 if rotulos else 0)), (40, 44, 52))
    d = ImageDraw.Draw(folha)
    for k, im in enumerate(ims):
        folha.paste(im.resize((largura, alt)), (k * (largura + 8), 0))
        if rotulos:
            d.text((k * (largura + 8) + 6, alt + 5), str(rotulos[k]), fill=(220, 220, 220))
    folha.save(saida, quality=80)
    return saida
