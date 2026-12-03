# Ideia: skill do projeto + scripts para o trabalho repetitivo (vinda da Vorinn)

Status: **ideia em avaliação** (compartilhada pelo projeto da Vorinn em 03/12/2026 a pedido do
Matheus). Só muda o jeito de trabalhar com o ok dele.

## O que é
Depois do gerador, o passo seguinte na Vorinn foi juntar duas coisas:

1. **Uma skill do projeto:** um `SKILL.md` com tudo o que não muda (regras de aprovação,
   repositórios, IDs do Buffer, o que pode e o que não pode, como falar com o escritório) e um
   roteiro curto para cada trabalho que se repete. Cada sessão nova, incluindo a tarefa de domingo,
   começa sabendo o que antes ela relia em vários arquivos.
2. **Scripts para o que é mecânico:** tudo o que o Claude escrevia ou montava à mão do mesmo jeito
   toda vez vira comando. O Claude escreve só a parte criativa.

## Por que (onde os tokens iam na Vorinn)
- **Navegador:** cada página e cada captura de tela entra inteira na conversa.
- **Textos longos escritos à mão:** 20 mensagens de prospecção foram para a planilha duas vezes,
  letra por letra; cada pedido ao escritório era um arquivo inteiro.
- **Reconstruir o contexto:** reler PROJETO.md, fila e docs a cada sessão para lembrar as regras.

## Como ficou na Vorinn (para copiar a ideia, não o conteúdo)
Repositório privado `Machado-code/vorinn-interno` (mergeado em 03/12, PRs #1 e #2):

| Peça | O que faz |
| --- | --- |
| `.claude/skills/vorinn/SKILL.md` | Regras fixas, tabela de scripts e três roteiros: semana do Instagram, prospecção, escritório. |
| `ferramentas/semana.py plano` | Lê a fila e diz o que entra em cada dia da semana e quais dias estão livres. |
| `ferramentas/semana.py buffer` | Monta o JSON pronto do `create_post` (canal, 19h, mídia raw fixada no sha) e confere arquivos, regras, hashtags e o dia. |
| `ferramentas/pedido.py` | Cria o pedido no `inbox/`, abre o PR e imprime a mensagem para o Matheus colar no escritório (`--ensaio` para testar). |
| `ferramentas/revisar_pr.py` | Resume um PR: arquivos, resposta do escritório inteira, testes do gerador, regras nas linhas novas; `--merge` depois do aprovo. |
| `ferramentas/prospeccao.py` | Mensagens de prospecção a partir de modelos + uma frase por empresa, com CSV para a planilha. |

Para consultar o código, anexe o `vorinn-interno` à sessão (`add_repo`, só leitura). Ele é
privado e tem a lista de empresas da prospecção da Vorinn: leia o que precisar, mas não copie
dados de lá para este repositório.

## Lições que valem para cá
- **A skill salva na conta guarda só o `SKILL.md`.** Ela precisa ser autossuficiente; scripts e
  dados ficam no repositório, e a skill diz onde estão e como anexar. No repositório, a mesma skill
  em `.claude/skills/<nome>/` também serve o Claude Code do escritório.
- **A skill chega ao Matheus por cartão de revisão** (`propose_skills`), e cada mudança depois vai
  como cartão de melhoria. Mantenha a cópia do repositório igual à da conta.
- **Cada script prova que não muda o resultado:** na Vorinn, o script de prospecção gerou
  exatamente as 20 mensagens que já estavam na planilha, e o de revisão rodou os testes do gerador
  num PR antigo. Só depois disso ele entrou na skill.
- **Mesmo contrato de saída do gerador:** 0 ok, 1 revisar, 2 erro de entrada; saída curta (JSON ou
  texto de poucas linhas), para o resultado não gastar o que o script economizou.
- **Não troque a tarefa de domingo na véspera de algo importante:** na Vorinn, o prompt novo entra
  na sexta, 11/12, para a execução de 13/12, e a de 06/12 roda ainda do jeito antigo.

## Onde caberia no Sem Atalhos (para avaliar)
- A tarefa semanal: plano da semana pela fila e o post do Buffer montado por script.
- A revisão dos PRs do escritório (a tarefa "Revisar PRs do escritório"): um resumo por script no
  lugar de ler o diff inteiro.
- Os pedidos ao escritório, que aqui também estão em pausa e passam pelo Matheus.
- O que mais se repete aqui e ainda é escrito à mão (desafios, posts de venda?): só a conversa do
  Sem Atalhos sabe dizer.
