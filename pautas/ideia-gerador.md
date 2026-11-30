# Ideia: gerador de posts por ficha (vinda da Vorinn)

Status: **aprovado em 30/11/2026** e em produção a partir da semana 3. Ideia compartilhada
pelo projeto da Vorinn em 28/11 a pedido do Matheus. Uso atual em `gerador/README.md`.
Só muda o jeito de produzir com o ok dele. A tarefa de domingo não muda o jeito de produzir
por conta própria; no máximo sugere, em uma linha do resumo, onde a ficha ajudaria.

## O que é
Na Vorinn, cada peça deixou de ser HTML escrito à mão. A ideia vira uma **ficha YAML** curta e
um comando monta o PNG ou o MP4 no padrão aprovado:

```bash
python3 -m gerador <ficha.yaml> --previa   # só prévia e checagens, em segundos
python3 -m gerador <ficha.yaml>            # peça final
```

Exemplo de ficha de Reel na Vorinn (é o vídeo inteiro):

```yaml
tipo: reel-mesa
gancho: "Quem trabalha no *sábado*?"
pecas:
  - {nome: Escala, icone: calendario, frase: "Monte a *escala* do evento"}
tela:
  arquivo: assets/unnar/gravacoes/portal-05-aviso-de-escala-no-sino.mp4
  frases: ["a equipe vê no *sino*", "e recebe por *e-mail*"]
```

Código e guia: repositório público `Machado-code/vorinn-social`, pasta `gerador/` e
`gerador/README.md` (depois do merge do PR #9 de lá).

## Por que economiza
- **Escrita menor:** escreve-se uma ficha de cerca de 1 KB em vez de um HTML de cerca de 20 KB
  por Reel.
- **Revisão menor:** confere-se uma única imagem pequena com os quadros principais (ou todos os
  slides), em vez de várias rodadas de screenshots.
- **Checagens automáticas:** o código acusa texto fora da área segura, arquivo ou fonte faltando
  e frases que ferem as regras do projeto.
- **Resultado na Vorinn:** a estimativa é algo como 10 vezes menos tokens por Reel e de 3 a 5
  vezes menos por carrossel.

## Como ficaria aqui
O Sem Atalhos está no meio do caminho: o modelo do Reels (`posts/modelos/reels-cronometro.html`)
já pede para "trocar só o bloco Conteúdo", e o `filmar_reels.py` e o `som_reels.py` já filmam e
sonorizam por `window.render(t)` e `window.eventosSom()`. O passo seguinte é esse bloco vir de
uma ficha. Os modelos de imagem (desafio, humor) ainda são HTML inteiro e precisariam virar
moldes.

**Não copiar da Vorinn:**
- **Visual:** fontes (Sora, Gelasio, Inter), dourado e moldura são da Vorinn e do Unnar. Aqui os
  moldes seguem a marca: papel #F5F7F6 com grade, tinta #16233F, caneta #D7263D, marca-texto
  #FFE066, DejaVu Sans Mono e DejaVu Serif, "sem/atalhos" no topo e "@sematalhos.dev" no rodapé.
- **Regras:** a lista `REGRAS` de `gerador/comum.py` é do Unnar (tempo real, GPS, reembolso...)
  e tem a regra `gancho-proibido`, que barra "comente <palavra> que eu...". No Sem Atalhos o
  "Comente AMOSTRA que eu te mando no direct" é a chamada oficial (DM automática do NicoChat),
  então essa regra não pode vir para cá. As regras daqui saem do `PROJETO.md` e do banco de
  pautas.

- **Tipos de ficha:**
  - desafio de segunda (A–D, PR, Parece certo, Qual você usaria?);
  - resposta de quarta (imagem);
  - Reels "cronômetro do bug";
  - carrossel de sexta (Passo a passo, Antes e depois, Mito ou verdade, Comparação, Anatomia);
  - versão do LinkedIn.
- **Checagens próprias do Sem Atalhos:**
  - código que passa da largura do slide ou do Reel;
  - no máximo 3 hashtags;
  - nada de promessa de emprego ou salário;
  - trecho dos guias maior que o permitido para divulgação.
- **Ganho extra que só existe aqui:** o gerador pode **compilar e rodar o C# do desafio** e
  conferir se a saída mostrada no post é a verdadeira. Hoje isso é pedido ao escritório a cada
  lote. Essa parte depende do `dotnet`, que a tarefa de domingo (na nuvem) não tem. Dois
  caminhos: o escritório roda na máquina do Matheus, ou um GitHub Actions com `setup-dotnet`
  roda a checagem em cada PR de semana e comenta o resultado, sem depender de ninguém.

## Protótipo (28/11, neste PR)
Pedido pelo Matheus para avaliar na segunda, 30/11. Não muda nada na produção: a tarefa de
domingo continua com os modelos HTML até ele aprovar.

- `gerador/`: `python3 -m gerador <ficha.yaml> [--previa]`. Tipos: desafio de segunda
  (A–D, Parece certo, PR, Qual você usaria?), resposta de quarta em imagem e Reels
  "cronômetro do bug" (Instagram e LinkedIn, com som). Guia em `gerador/README.md`.
- `fichas/exemplos/`: seis fichas, com o resultado em `fichas/exemplos/saida/`. A ficha do
  D01 (desafio e Reels) é a mesma pauta da semana 2: dá para comparar com o que a tarefa de
  domingo fizer à mão.
- `.github/workflows/conferir-csharp.yml`: em todo PR que mexe em `fichas/` ou `gerador/`, o
  GitHub compila e roda o C# de cada ficha (.NET 8, cultura pt-BR) e confere a saída ou a
  exceção esperada. Substitui o pedido de conferência ao escritório a cada lote.

**Quanto economiza (estimativa, semana com desafio e Reels):**

| | Hoje | Com ficha |
|---|---|---|
| Escrever o desafio | HTML + texto, ~3,6 KB | ficha de ~1,2 KB |
| Escrever o Reels | bloco do modelo + texto, ~3,0 KB | ficha de ~1,5 KB |
| Conferir as imagens | ~10 leituras de imagem cheia (~1.500 tokens cada) | 2 prévias pequenas (~300 e ~860 tokens) |
| Total aproximado | ~17 mil tokens, mais releituras quando algo sai errado | ~2 mil tokens |

A maior economia vem de conferir uma prévia pequena em vez de várias imagens cheias. Quando
o carrossel de sexta entrar no gerador (hoje são 5 HTMLs, ~25 KB), a economia da semana
cresce mais.

**Como a tarefa de domingo mudaria (só depois do ok):** para segunda e quarta, ela escreve
as fichas em `fichas/AAAA-MM/`, roda com `--previa`, olha só a prévia, gera as peças e abre
o PR; o GitHub confere o C# no próprio PR. Sexta continua pelos modelos até o carrossel
entrar no gerador.

## Próximo passo, se o Matheus aprovar
Começar pelo formato que mais se repete (o desafio de segunda), com uma ficha e a checagem
do código, e manter os modelos HTML atuais como estão até o gerador cobrir cada formato.
Divisão sugerida: o claude.ai escreve o formato das fichas, os moldes e as checagens de texto
(Python, sem .NET); o escritório escreve e testa a checagem do C#, por pedido em `inbox/`.
