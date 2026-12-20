---
formato: desafio (pr)
imagem: desafio-05.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-05/seg-D26.yaml
---

# Instagram

O PR só queria tirar os cancelados do relatório. Levou o Hugo junto.

Lembra do Hugo, do desafio de 07/12? Ele nunca fez um pedido e, depois da correção, aparecia com 0. Agora o PR acrescenta uma linha só: um WHERE para não contar pedido cancelado.

Você aprovaria? Aprova ou pede mudança, e comenta o porquê. A resposta sai na quarta.

#sql #backend #dotnet

# LinkedIn

O PR só queria tirar os cancelados do relatório. Levou o Hugo junto.

Há duas semanas, o desafio aqui foi um relatório de pedidos por cliente em que o Hugo, que nunca comprou, aparecia com 1 pedido. A correção foi trocar o COUNT(*) pela contagem do id do pedido, e ele passou a aparecer com 0.

Agora chegou o pedido seguinte: pedido cancelado não pode entrar na conta. O PR acrescenta uma linha, um WHERE no status, e a consulta roda sem erro. É o tipo de mudança de uma linha que costuma ser aprovada pelo celular, entre uma reunião e outra.

Você aprovaria esse PR? Aprova ou pede mudança, e comenta o porquê. A resposta sai na quarta.

#sql #backend #dotnet

Texto alternativo da imagem: Desafio da semana #5: "Você aprovaria esse PR?" PR #105, "Relatório ignora pedidos cancelados". Objetivo: não contar pedido cancelado; o Hugo, que nunca comprou, continua com 0. O diff de SQL: SELECT c.nome, COUNT(p.id) AS pedidos FROM clientes c LEFT JOIN pedidos p ON p.cliente_id = c.id; entra a linha WHERE p.status <> 'cancelado'; GROUP BY c.id, c.nome. Abaixo: "Aprova ou pede mudança? Comenta o porquê."
