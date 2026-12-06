---
formato: desafio (pr)
imagem: desafio-03.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-03/seg-D13.yaml
---

# Instagram

A pegadinha de SQL mais comum em entrevista, agora num code review.

O PR troca JOIN por LEFT JOIN para o relatório mostrar também quem nunca comprou, como o Hugo. O objetivo é ele aparecer com 0 pedidos.

Você aprovaria? Aprova ou pede mudança, e comenta o porquê. A resposta sai na quarta.

#sql #backend #dotnet

# LinkedIn

A pegadinha de SQL mais comum em entrevista técnica também aparece em code review, só que ninguém avisa que é pegadinha.

O pedido era simples: o relatório de pedidos por cliente precisa mostrar também quem nunca comprou, com 0. O PR troca o JOIN por LEFT JOIN, a consulta roda sem erro e o Hugo, que nunca fez um pedido, passa a aparecer na lista.

Relatórios assim costumam alimentar painel, meta de vendas e campanha de reativação, e um número que parece possível passa fácil pela revisão.

Você aprovaria do jeito que está? Se pedir mudança, qual seria? A resposta sai na quarta.

#sql #backend #dotnet

Texto alternativo da imagem: Desafio da semana #3: "Você aprovaria esse PR?" PR #103, "Relatório mostra clientes sem pedido". Objetivo: o Hugo, que nunca fez pedido, aparecer com 0. O diff de SQL: SELECT c.nome, COUNT(*) AS pedidos FROM clientes c; sai a linha JOIN pedidos p ON p.cliente_id = c.id e entra LEFT JOIN pedidos p ON p.cliente_id = c.id; GROUP BY c.id, c.nome. Abaixo: "Aprova ou pede mudança? Comenta o porquê."
