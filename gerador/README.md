# Gerador de posts do Sem Atalhos

Cada post da semana vira uma **ficha YAML** curta. O código monta as peças no visual da
marca e confere as regras do projeto. Para revisar, basta olhar uma prévia pequena: ninguém
escreve HTML à mão nem abre imagem em tamanho cheio. O objetivo é gastar menos uso por
semana. Aprovado pelo Matheus em 30/11 para a produção, a partir da semana 3.

```bash
python3 -m gerador plano                                      # o que sai na próxima semana pendente
python3 -m gerador esqueleto                                  # cria as 3 fichas já preenchidas pelo banco
python3 -m gerador semana fichas/AAAA-MM/semana-NN --previa   # prévia única e checagens (rápido)
python3 -m gerador semana fichas/AAAA-MM/semana-NN            # peças + .md + plano do Buffer
python3 -m gerador <ficha.yaml> [--previa]                    # uma ficha só
python3 -m gerador.csharp fichas                              # confere o C# (precisa do .NET)
```

Para cada ficha, sai `OK`, `REVISAR` (com a lista de `PROBLEMA`) ou `ERRO`. O modo
`semana` junta as prévias em `previa-semana.jpg` e, sem `--previa`, escreve
`plano-buffer.json` com o texto, o horário (Instagram 19h, LinkedIn 8h30) e os arquivos de
cada post, com caminhos a partir da raiz do repositório.

Requisitos: Python 3 com `pyyaml`, `jinja2`, `playwright`, `Pillow`, `numpy`, `scipy` e
`img2pdf`; Google Chrome em `/usr/bin/google-chrome` (ou `CHROME_PATH`); `ffmpeg`; fontes
DejaVu. A checagem do C# só precisa de `pyyaml` e do .NET SDK 8 ou mais novo, e roda
sozinha no GitHub Actions em todo PR que mexe em `fichas/` ou `gerador/`.

Inspirado no gerador da Vorinn, mas com visual, regras e formatos do Sem Atalhos. As
regras de lá, inclusive a que barra "comente <palavra>", não valem aqui.

## Plano e esqueleto da semana
`plano` lê a Fila do banco de pautas (primeira semana `pendente`, ou `--semana N`) e mostra,
em poucas linhas, as datas, as 3 pautas, a fase de venda, onde vai a chamada AMOSTRA e as
hashtags. `esqueleto` cria `fichas/AAAA-MM/semana-NN/` com `seg-*.yaml`, `qua-*.yaml` e
`sex-*.yaml`, já com tudo o que o banco tem: código, alternativas, resposta, explicação,
datas, nomes de saída, hashtags, a chamada da fase, a AMOSTRA no dia certo e o palpite do
C# (conferido depois pelo GitHub). O trecho do banco de cada pauta vai como comentário no
topo da ficha, para não ser preciso ler o banco inteiro. O que é criação fica marcado com
`PREENCHER`, e o gerador marca REVISAR enquanto houver algum. Não sobrescreve ficha
existente sem `--forcar`.

## Checagem semanal (domingo, antes dos rascunhos)
`metricas <entrada.json>` recebe os números dos posts publicados (um JSON curto montado a
partir do Buffer, formato no topo de `gerador/metricas.py`), descobre a pauta de cada post
pela data (semana da Fila e dia), grava o histórico em `pautas/metricas.csv` (rodar de novo
atualiza, não duplica) e mostra, por canal, os 3 melhores posts, as medianas por formato e
por tema e o que ficou fora da curva. Com menos de 4 semanas de dados só descreve; a partir
de 4, diz o formato de desafio e o tema que mais engajam e, se um desafio mais alinhado a
isso estiver até 5 semanas adiante na Fila, sugere a troca com o comando pronto.
`trocar-desafio N M` faz essa troca: só as colunas Desafio e Seg, só entre semanas
pendentes; quarta e sexta ficam onde estão, e desafio de SQL não vai para semana de Reels
(o Reels roda C#). A troca entra no PR da semana, com o aprovo.

## Campos comuns
`tipo`, `formato`, `saida` (caminho sem extensão, ex.: `posts/2026-12/desafio-03`),
`data` (AAAA-MM-DD do post, para o plano do Buffer), `semana` (número da semana da Fila,
para as regras de fase), `instagram`, `linkedin`, `csharp` (opcional) e `linguagem`
(`csharp` por padrão; `sql` ou `text` mudam o realce do código; nos blocos de carrossel,
`linguagem` vai no próprio bloco).

Marcação nos textos das imagens: `*palavra*` vira marca-texto, `!palavra!` fica em
vermelho e `` `codigo` `` usa a fonte mono.

## Segunda: `tipo: desafio` (uma imagem)
| `formato` | Campos |
|---|---|
| `a-d` | `codigo`, `opcoes: {A: .., B: .., C: .., D: ..}` |
| `parece-certo` | `codigo` |
| `pr` | `pr_titulo`, `pr_numero`, `codigo` em diff (linhas com `+ `, `- ` ou dois espaços; use `codigo: \|2`) |
| `qual-usaria` | `codigo_a`, `codigo_b` |

Mais `numero` (da semana) e `alt`. Opcionais: `titulo`, `sub`, `nota`.

## Quarta: `tipo: resposta` (imagem) ou `tipo: reels-cronometro`
- **Resposta:** `resposta` (ex.: `"A) 0"`), `sub`, `codigo`, `destacar: [2]`,
  `notas: {2: "↑ ..."}`, `final` (parágrafos), `numero` e `alt`.
- **Reels "cronômetro do bug":**
  - `codigo` com até 6 linhas e 40 caracteres, com a expressão do bug entre `[[` e `]]`;
  - `correcao`, o texto que entra antes da expressão (ex.: `"(double)"`);
  - `saida_errada`, `saida_certa` e `watch`, em que `*x*` marca o valor;
  - `legendas`: 5 frases, uma por fase (código, saída errada, breakpoint, explicação e
    correção), cada uma com no máximo 2 linhas;
  - opcionais: `titulo`, `sub`, `arquivo`, `origem`, `comando` e `chamada`.

  Gera o MP4 do Instagram, o do LinkedIn (com outra chamada final), a capa e o `.md`.
  `csharp: true` confere a saída errada e a corrigida.

## Sexta: `tipo: carrossel` (1 a 10 slides)
`formato`: `passo-a-passo`, `antes-e-depois`, `mito-ou-verdade`, `comparacao`,
`anatomia`, `bug-real` (5 a 7 slides; contado como cenário), `dev-raiz-responde` (exige
`pergunta_real`, dizendo de onde veio a dúvida), `venda`, `humor-leve` ou
`humor-com-licao`. Com 2 slides ou mais, gera um PNG por slide (`<saida>-N.png`) e o PDF
para o LinkedIn; com 1 slide, gera só `<saida>.png`.

Cada slide tem `titulo` (aceita `\n`), `num` (prefixo vermelho, ex.: `"3."`), `sub`,
`alt` e `blocos`, na ordem:

| Bloco | Exemplo |
|---|---|
| `codigo` | `{codigo: "...", destacar: [1], apagar: [2], circular: [3], notas: {3: "← ..."}, cabecalho: [Program.cs, sugestão da IA], escuro: true, tamanho: 26}` |
| `texto` | `"parágrafo"` ou uma lista de parágrafos; `tamanho` opcional |
| `nota` | frase em vermelho itálico (aceita `\n`) |
| `rotulo`, `pequena` | legenda cinza acima de um bloco; nota pequena |
| `destaque` | frase grande; `tamanho` opcional |
| `tabela` | `[[NullReferenceException, algo era null], ...]` |
| `lista` | `[{titulo, texto, extra}]`, numerada (`numeros: false` tira os números) |
| `colunas` | `[{titulo, vermelha: true, linhas: [...], codigo: "..."}, {...}]` |
| `selos` | `["✓ compila", {texto: "? está certo", alerta: true}]` |
| `preco` | `{valor: "R$ 47", rotulo: "pagamento único", detalhes: "..."}` |

Qualquer bloco aceita `colado: true` (menos espaço acima). Exemplos de cada formato em
`fichas/exemplos/`.

## Checagens
- **Código:** linhas e largura (desafio: 12 x 48; Reels: 6 x 40, já com a correção;
  carrossel: 14 x 52; colunas: 10 x 26).
- **Layout:** código passando da folha, texto passando da margem ou encostando no rodapé;
  no Reels, título ou legenda com mais de 2 linhas, terminal ou tela final que não cabem.
- **Textos:**
  - no máximo 3 hashtags e nada de promessa de emprego ou salário;
  - no LinkedIn, nada de "link na bio" nem chamada AMOSTRA;
  - AMOSTRA nunca no desafio de segunda nem no post de venda;
  - o nome do Matheus nunca nas imagens;
  - Bug real sempre como cenário;
  - fase de venda pela `semana`: nas semanas 1 e 2, sem link; nas 3 e 4, a resposta cita
    o Guia.
- **C#:** com `csharp` na ficha, compila e roda com cultura pt-BR e compara com `saida`
  ou confere a `excecao`. Sem .NET, a checagem fica "pulada" e quem confere é o GitHub.

As checagens não substituem o olho: a prévia continua sendo conferida antes de pedir o
"aprovo".
