---
formato: resposta
imagem: resposta-05.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-05/qua-D26.yaml
---

# Instagram

Resposta: pede mudança.

O LEFT JOIN cria para o Hugo uma linha com os campos do pedido em NULL. Só que NULL <> 'cancelado' não dá verdadeiro, dá NULL, e o WHERE descarta essa linha. O Hugo some do relatório e o LEFT JOIN, na prática, vira um JOIN comum.

A correção é levar o filtro do pedido para o ON. Ali ele só escolhe quais pedidos entram, sem tirar o cliente, e o Hugo volta com 0.

Esse tipo de detalhe é treinado no Guia 3 do Dev Raiz.

#sql #backend #dotnet

# LinkedIn

Resposta do desafio de segunda: eu pediria mudança.

O LEFT JOIN cria para o Hugo uma linha com os campos do pedido em NULL. NULL <> 'cancelado' não dá verdadeiro, dá NULL, e o WHERE só deixa passar o que é verdadeiro. A linha do Hugo é descartada e o LEFT JOIN, na prática, vira um JOIN comum.

A correção é levar o filtro para o ON: LEFT JOIN pedidos p ON p.cliente_id = c.id AND p.status <> 'cancelado'. Ali ele só escolhe quais pedidos entram na junção, sem tirar o cliente, e o Hugo volta com 0. Remendar no WHERE com OR p.status IS NULL parece resolver, mas quem só tem pedidos cancelados continua sumindo.

Esse tipo de detalhe é treinado no Guia 3 do Dev Raiz.

#sql #backend #dotnet

Texto alternativo da imagem: Resposta do desafio #5: pede mudança. Para o Hugo, p.status é NULL, e NULL <> 'cancelado' não dá verdadeiro: o WHERE descarta a linha e ele some do relatório. Abaixo, a consulta corrigida: SELECT c.nome, COUNT(p.id) AS pedidos FROM clientes c LEFT JOIN pedidos p ON p.cliente_id = c.id AND p.status <> 'cancelado' GROUP BY c.id, c.nome, com a linha do AND destacada e a nota "o filtro do pedido vai no ON". Texto final: no WHERE, o filtro roda depois do LEFT JOIN e joga fora a linha com NULL, e o LEFT JOIN vira um JOIN comum; no ON, ele só escolhe quais pedidos entram, e o Hugo volta com 0.
