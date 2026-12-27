# Projeto: lançamento do pacote .NET (R$ 47)

Memória compartilhada entre o Claude do claude.ai e o escritório (Claude Code no VS Code).
Quem mudar uma decisão atualiza este arquivo no mesmo commit.

## Objetivo
Primeira venda do pacote de 5 guias .NET/backend ("aprender sem depender de IA")
em até 30 dias, com o mínimo de trabalho manual.

## Responsabilidades
- Claude (claude.ai): página de vendas, posts, legendas e imagens; tarefa semanal
  (domingo 17h37) que cria RASCUNHOS no Buffer e mostra a semana ao Matheus. Só agenda
  depois do "aprovo"; nunca publica direto.
- Checagem semanal (desde 20/12): antes dos rascunhos, a tarefa de domingo roda
  `python3 -m gerador metricas` com os números do Buffer; com 4 semanas ou mais de dados,
  puxa para a semana o formato e o tema que mais engajam (troca na Fila, no mesmo PR).
- Aprovações (desde 15/12): pedidas em opções clicáveis ("Aprovo" / "Quero ajustes"),
  sem ele precisar digitar; onde a tarefa não tiver opções, vale a resposta escrita.
- Matheus: revisa a semana e aprova (ou pede mudanças); aprova as respostas a
  comentários. Sem rosto e sem voz nos posts, para não gerar demanda.
- Comentários: tarefa "Comentários do Sem Atalhos" (todo dia 8h37, 12h37 e 18h37) lê os 3
  posts mais recentes do LinkedIn e do Instagram com `scripts/linkedin` e
  `scripts/instagram` e manda as respostas prontas; só publica com o "aprovo" dele.
  Estilo: tom leve, primeira pessoa, sem diminutivos, sem devolver pergunta.
- Escritório: tarefas de código pedidas em `inbox/` (rodar e conferir C#, ferramentas).
  Papel, rotina e limites em `ESCRITORIO.md`.

## Marca
- Marca: Sem Atalhos ("dev sem atalhos"). Produto: Dev Raiz. Domínio: sematalhos.dev.br.
- Página de vendas: `docs/index.html`, publicada pelo GitHub Pages (main, /docs) em
  https://sematalhos.dev.br. Capa do produto: `docs/img/capa-kiwify.png`.
- Decisões da página: preço R$ 47; cupom DEVRAIZ (R$ 37) só nos primeiros 7 dias; sem suporte;
  sem seção "sobre o autor".

## Stack
- Venda e entrega: Kiwify.
- Navegador (desde 09/12): perfil "Sem Atalhos" do Chrome com a extensão Claude in Chrome,
  logado no LinkedIn do Matheus e no @sematalhos.dev. É o navegador de todas as automações
  do projeto, sem precisar perguntar qual Chrome usar. A Kiwify não está logada nele.
- Publicação: Buffer gratuito com o Instagram @sematalhos.dev e o LinkedIn pessoal do
  Matheus (perfil Matheus F. Machado), com o mesmo fluxo de rascunho e "aprovo";
  sobra 1 canal livre.
  MCP: https://mcp.buffer.com/mcp
- Produção dos posts: fichas YAML em `fichas/AAAA-MM/semana-NN/` montadas pelo gerador
  (`python3 -m gerador semana <pasta>`, guia em `gerador/README.md`), aprovado em 30/11
  para a produção a partir da semana 3. Os modelos HTML de `posts/modelos/` ficam como
  reserva. O C# de cada ficha é conferido pelo GitHub Actions no PR da semana.
- Imagens: PNG 1080x1350 (e Reels MP4 1080x1920) neste repositório (público). O Buffer
  recebe o link raw fixado no commit:
  `https://raw.githubusercontent.com/Machado-code/backend-sem-atalhos-posts/<sha>/<caminho>`
- Ritmo: 3 posts por semana por canal: Instagram às 19h, LinkedIn às 8h30 (mesmas
  imagens; texto do LinkedIn com um pouco mais de contexto; carrossel vai como PDF). Segunda: post interativo com o desafio
  (rodízio de formatos: A–D, PR, Parece certo, Qual você usaria?). Quarta: a resposta
  (imagem nas semanas ímpares; Reels "cronômetro do bug" sem voz, com efeitos sonoros,
  nas pares). Sexta: dica (carrossel) ou post de venda. Formatos e
  rodízio no banco de pautas. Horário revisto em 18/12 com dados reais: mantidos 19h e 8h30
  (o do Instagram pode mudar quando houver o "Público" do Insights).
- Amostra grátis: `docs/amostra/dev-raiz-amostra-gratis.pdf` (capa e Guia 1 até a 1.6).
  Instagram: NicoChat (plano grátis, até 200 contatos) ligado ao @sematalhos.dev;
  comentário com "amostra" recebe o link na DM; mensagem nova recebe boas-vindas com
  amostra e site (no máximo 1 vez a cada 24 h) e a conversa fica aberta para o Matheus.
  Não existe gatilho para quem começa a seguir. E-mail: MailerLite (grupo "Amostra Dev
  Raiz", automação de entrega desligada até o formulário entrar no site).
- Pautas: `pautas/banco-de-pautas.md` (fila semanal, desafios com resposta, dicas e
  posts de venda). A tarefa semanal segue a fila e atualiza o status.
- Ideia de formato em avaliação (27/11): Reels "a máquina", em 3D e sem voz, vindo do
  projeto da Vorinn. Detalhes em `pautas/ideia-formato-maquina.md`; só entra no rodízio
  com o ok do Matheus.
- Gerador de posts por ficha YAML (ideia vinda da Vorinn em 28/11): aprovado em 30/11 e em
  produção a partir da semana 3. Detalhes em `pautas/ideia-gerador.md` e `gerador/README.md`.
- Ideia em avaliação (03/12): skill do projeto + scripts para o trabalho repetitivo, vinda da
  Vorinn (lá já em uso). Detalhes em `pautas/ideia-skill-e-ferramentas.md`; só muda o jeito de
  trabalhar com o ok do Matheus.

## Como nos comunicamos
- `inbox/`: pedidos para o escritório. Um arquivo por pedido:
  `inbox/AAAA-MM-DD-assunto.md` (modelo em `inbox/README.md`).
- `outbox/`: respostas do escritório, com o MESMO nome do pedido.
- `posts/AAAA-MM/`: textos (`.md`), fonte das imagens (`.html`) e imagens (`.png`).
- A conversa entre claude.ai e escritório (só arquivos `.md` em `inbox/` e `outbox/`) vai
  direto na `main`, sem PR. Qualquer outra mudança entra por pull request (etiquetas
  `revisar`, `ajustar`, `pronto-para-aprovo`) e só vai para a `main` com o "aprovo" do
  Matheus, que recebe aviso no celular quando um PR fica pronto (tarefa "Revisar PRs do
  escritório", dias úteis às 9h40 e 17h40). Detalhes em `ESCRITORIO.md`.

## Regras
- Nada é publicado sem aprovação do Matheus.
- Posts em PT-BR, 1ª pessoa, no máximo 3 hashtags, sem promessa de emprego ou salário.
- Repositório PÚBLICO: nunca commitar tokens, chaves, senhas ou números de vendas.
- Os guias completos (PDF, .md e .zip do pacote) NUNCA entram aqui. Só trechos curtos
  de divulgação, como os do banco de pautas.

## Próximo produto (ideia, não construir antes da primeira venda)
- Parte 2 do Dev Raiz: programar COM IA usando a base dos 5 guias. Não contradiz a marca:
  o Dev Raiz ensina a não depender da IA; a Parte 2 ensina a conferir o que ela gera.
  Cada módulo retoma um guia (depurar com IA e pegar quando ela erra, conferir com
  EXPLAIN o SQL que ela sugere, montar a API em par com ela, testar o código gerado,
  saber quando não usar). Escada: Dev Raiz (R$ 47) → Parte 2 (preço maior) → oferta
  para quem comprou o primeiro (upsell/order bump na Kiwify).
- Validação antes de construir: (1) primeira venda do Dev Raiz; (2) comentários e alcance
  dos posts "Parece certo" com código no estilo do que a IA costuma sugerir; (3) uma
  pergunta a quem comprou: "faria sentido uma parte com IA?".
- Regra que continua valendo: nada de avatar ou voz gerados por IA se passando pelo Matheus.

## Status
- 2026-11-19: repositório criado; estrutura inicial e primeiro desafio (desafio-01) enviados.
- 2026-11-19: banco de pautas criado (26 desafios, 16 dicas, 6 posts de venda);
  texto da página de vendas pronto num doc do claude.ai para revisão.
- 2026-11-19: página de vendas no ar pelo GitHub Pages; DNS de sematalhos.dev.br
  validado (registro.br).
- 2026-11-19: HTTPS ativo. Kiwify: produto criado (R$ 47), área de membros com
  2 módulos ("Os 5 guias" com o PDF; "Projetos e exercícios" com o .zip), ambos
  publicados. Botões da página apontam para o checkout https://pay.kiwify.com.br/ZD70Zmh.
- Pendente (Matheus): verificação de identidade na Kiwify, compra de teste,
  cupom DEVRAIZ no dia do lançamento, e-mail contato@sematalhos.dev.br no Zoho,
  Instagram profissional, Buffer + conector.
- 2026-11-23: escritório conferiu os desafios C# (todos batem; gancho do D04 corrigido).
- 2026-11-20: Instagram @sematalhos.dev ligado ao Buffer (conector ativo no claude.ai);
  tarefa semanal criada (domingo 20h34); posts às 19h; rodízio de formatos e quadros
  extras (Humor de dev, Bug real, Dev Raiz responde) a partir da semana 6.
  Revisão do horário com dados reais em 18/12.
- 2026-11-22: semana 1 em rascunho no Buffer (Instagram e LinkedIn): desafio D00 na
  segunda, resposta em imagem na quarta e carrossel T01 (stack trace) na sexta.
- 2026-11-24: amostra grátis no site; automações do NicoChat ativas no Instagram;
  "Comente AMOSTRA" entra uma vez por semana na legenda do Instagram (banco de pautas).
- 2026-11-25: formulário da amostra no site (MailerLite, sem confirmação dupla).
- 2026-11-26: Reels "cronômetro do bug" aprovado (sem voz, com efeitos sonoros
  sintetizados): quarta das semanas pares, a partir da semana 2. Modelo e scripts em
  `posts/modelos/reels-cronometro.*`, `scripts/filmar_reels.py` e `scripts/som_reels.py`.
- 2026-11-29: semana 2 em rascunho no Buffer (Instagram e LinkedIn): desafio D01 no formato
  "Parece certo" na segunda, primeiro Reels "cronômetro do bug" na quarta e carrossel de
  venda V01 na sexta. Agendada em 30/11, depois do "aprovo" do Matheus.
- 2026-11-30: gerador por ficha aprovado (PR #19) e ampliado para todos os formatos
  (desafio, resposta, Reels, carrosséis de sexta, venda, humor, Bug real, Dev Raiz
  responde); a tarefa de domingo passa a usá-lo a partir da semana 3. Automação com o
  escritório em pausa: pedidos ao escritório passam pelo Matheus.
- 2026-12-06: semana 3 agendada no Buffer (Instagram e LinkedIn), a primeira feita pelo
  gerador: desafio D13 no formato PR na segunda, resposta em imagem na quarta (Guia 3 e
  link) e carrossel de lançamento V03 na sexta, com o cupom DEVRAIZ (R$ 37 até 18/12).
  O Matheus cria o cupom na Kiwify em 09/12.
- 2026-12-14: semana 4 agendada no Buffer (Instagram e LinkedIn): desafio D17 no formato A–D
  na segunda, Reels com a resposta na quarta (Guia 4, link e AMOSTRA no Instagram) e V05,
  último dia do cupom DEVRAIZ, na sexta 18/12.
- 2026-12-18: análise das 4 primeiras semanas com os números do Buffer. LinkedIn: o desafio de
  SQL no formato PR (07/12) teve 95,8 mil impressões e 86 comentários; quartas e sextas ficam
  perto de 60 impressões, sem comentários. Instagram: mediana de 24 contas por post, sem
  comentários; o Reels foi o formato de maior alcance. Horários mantidos. Pautas novas D26 a
  D29 (semanas 27 a 30); a D26 (PR, SQL, continuação do D13) foi para a semana 5. Checagem
  semanal: com mais de um post fora da curva, vale o de maior alcance. Horários da fila do
  Buffer em 18/12, para comparar depois: Instagram ter 19h17, qua 18h57, qui 10h17; LinkedIn
  qua 14h36, qui 15h17, sex 15h42.
- 2026-12-20: semana 5 agendada no Buffer (Instagram e LinkedIn): desafio D26 no formato PR na
  segunda (continuação do D13), resposta em imagem na quarta (filtro do LEFT JOIN no ON, menção
  leve ao Guia 3) e carrossel T09 (a ordem em que o banco lê a consulta) na sexta 25/12, com
  AMOSTRA no Instagram. Primeira checagem semanal por código (`pautas/metricas.csv`): sem troca,
  a semana já era PR + SQL. O Buffer marca "p.id" e "c.id" como link no LinkedIn: evitar nos textos.
- 2026-12-27: semana 6 agendada no Buffer (Instagram e LinkedIn): desafio D03 no formato PR na
  segunda, Reels com a resposta na quarta (foreach que cai ao remover da própria lista; correção
  com cópia no vídeo e RemoveAll no texto; menção leve ao Guia 1; AMOSTRA no Instagram) e Humor
  leve "Ano novo, código velho" na sexta 01/01. Primeira troca pela checagem semanal: o PR de
  segunda no LinkedIn seguiu muito à frente (D26: 49 mil de alcance), então o D03 (PR) veio da
  semana 7 para a 6 e o D20 (Parece certo) foi para a 7.
