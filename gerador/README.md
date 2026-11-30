# Gerador de posts do Sem Atalhos (protótipo)

A pauta vira uma **ficha YAML** curta e o código monta a peça no visual da marca, com as
checagens do projeto. Ninguém escreve nem corrige HTML à mão, e para conferir basta olhar
uma imagem pequena de prévia. O objetivo é gastar menos uso por semana.

Inspirado no gerador da Vorinn, mas com visual, regras e formatos do Sem Atalhos. As regras
de lá (inclusive a que barra "comente <palavra>") não valem aqui.

```bash
python3 -m gerador fichas/AAAA-MM/<nome>.yaml --previa   # só prévia e checagens (segundos)
python3 -m gerador fichas/AAAA-MM/<nome>.yaml            # peça final + .md com os textos
python3 -m gerador.csharp fichas                          # confere o C# (precisa do .NET)
```

Saída: `OK` (0), `REVISAR` (1, com a lista de `PROBLEMA`) ou `ERRO NA FICHA` (2).
Olhe só o `*-previa.jpg`, nunca o HTML gerado nem quadro por quadro.

Requisitos: Python 3 com `pyyaml`, `jinja2`, `playwright`, `Pillow`, `numpy` e `scipy`;
Google Chrome em `/usr/bin/google-chrome` (ou `CHROME_PATH`); `ffmpeg`; fontes DejaVu.
A checagem do C# só precisa de `pyyaml` e do .NET SDK 8 ou mais novo.

## Tipos de ficha
Exemplos completos em `fichas/exemplos/` (e o resultado em `fichas/exemplos/saida/`).

**Desafio de segunda** (`tipo: desafio`), PNG 1080x1350 + `.md`:

| `formato` | Campos próprios |
|---|---|
| `a-d` | `codigo`, `opcoes: {A: .., B: .., C: .., D: ..}` |
| `parece-certo` | `codigo` |
| `pr` | `pr_titulo`, `pr_numero`, `codigo` em diff: cada linha começa com `+ `, `- ` ou dois espaços (use `codigo: \|2`) |
| `qual-usaria` | `codigo_a`, `codigo_b` |

Comuns: `numero` (da semana), `saida` (caminho sem extensão), `alt`, `instagram`,
`linkedin`, `csharp`. Opcionais: `titulo`, `sub`, `nota` (trocam os textos padrão do
formato). Em `sub`, `*palavra*` vira marca-texto e `` `codigo` `` vira mono.

**Resposta de quarta em imagem** (`tipo: resposta`): `resposta` (ex.: `"A) 0"`), `sub`,
`codigo`, `destacar: [2]` (linhas com marca-texto), `notas: {2: "↑ ..."}` (nota em
vermelho depois da linha), `final` (parágrafos).

**Reels "cronômetro do bug"** (`tipo: reels-cronometro`), gera `<saida>.mp4` (Instagram),
`<saida>-linkedin.mp4`, `<saida>-capa.png` e `.md`:
- `codigo` com até 6 linhas e 40 caracteres, e a expressão do bug entre `[[` e `]]`;
- `correcao`: texto que entra antes da expressão (ex.: `"(double)"`);
- `saida_errada`, `saida_certa`, `watch`: `*x*` marca o valor;
- `legendas`: 5 frases, uma por fase (código, saída errada, breakpoint, explicação,
  correção), no máximo 2 linhas cada;
- opcionais: `titulo`, `sub`, `arquivo`, `origem`, `comando`, `chamada`;
- `csharp: true` confere a saída errada e a corrigida.
Usa o modelo aprovado `posts/modelos/reels-cronometro.html`: o gerador só escreve o bloco
"Conteúdo do Reels" e chama `scripts/filmar_reels.py` e `scripts/som_reels.py`.

## Checagens
- **Código:** linhas e largura (imagem: 12 x 48; Reels: 6 x 40, já com a correção).
- **Layout:** código passando da folha, texto passando da margem ou encostando no rodapé;
  no Reels, título ou legenda com mais de 2 linhas, terminal ou tela final que não cabem.
- **Textos:** no máximo 3 hashtags; nada de promessa de emprego ou salário; nada de
  "link na bio" nem chamada AMOSTRA no LinkedIn; AMOSTRA nunca no desafio de segunda;
  o nome do Matheus nunca nas imagens.
- **C#** (`csharp` na ficha): compila e roda com cultura pt-BR e compara com `saida` ou
  confere a `excecao`. Roda sozinho no GitHub Actions em todo PR que mexe em `fichas/`
  (`.github/workflows/conferir-csharp.yml`). Sem .NET, fica "pulado".

As checagens não substituem o olho: a prévia ainda é conferida antes de pedir o "aprovo".

## Ainda não cobre
Carrossel de sexta (Passo a passo, Antes e depois, Mito ou verdade, Comparação,
Anatomia), posts de venda e quadros de humor. Até lá, seguem pelos modelos HTML.
