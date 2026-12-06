---
formato: resposta
imagem: resposta-03.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-03/qua-D13.yaml
---

# Instagram

Resposta: pede mudança.

Com o LEFT JOIN, o Hugo ganha uma linha com os campos do pedido em NULL. O COUNT(*) conta linhas, então ele aparece com 1 pedido sem nunca ter comprado.

A correção é contar uma coluna do pedido: COUNT(p.id) ignora o NULL e mostra o certo, 0.

Esse é um dos detalhes que o Guia 3 treina. O link está no perfil.

Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct.

#sql #backend #dotnet

# LinkedIn

Resposta do desafio de segunda: eu pediria mudança.

O LEFT JOIN cria uma linha para o Hugo com os campos do pedido em NULL. COUNT(*) conta linhas, não pedidos, então ele aparece com 1. Contando uma coluna do pedido, como o id, o NULL é ignorado e o relatório mostra o certo: 0.

É o tipo de erro que passa no teste rápido, porque todo cliente que já comprou continua com o número certo. Só quem nunca comprou fica errado, e era justamente esse grupo que o PR queria mostrar. Na revisão, eu sempre pergunto o que acontece com a linha que o LEFT JOIN cria.

Esse é um dos detalhes que o Guia 3 treina. https://sematalhos.dev.br

#sql #backend #dotnet

Texto alternativo da imagem: Resposta do desafio #3: pede mudança. Com o LEFT JOIN, o Hugo ganha uma linha com o pedido em NULL, e o COUNT(*) conta essa linha: 1. Abaixo, a consulta corrigida, com a linha SELECT c.nome, COUNT(p.id) AS pedidos destacada e a nota "COUNT(p.id) ignora o NULL". Texto final: COUNT(*) conta linhas, COUNT(p.id) conta pedidos e o Hugo fica com 0; quem já comprou não muda, só quem nunca comprou estava errado.
