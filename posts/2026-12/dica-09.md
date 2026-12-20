---
formato: passo-a-passo
imagens: [dica-09-1.png, dica-09-2.png, dica-09-3.png, dica-09-4.png, dica-09-5.png, dica-09-6.png]
pdf_linkedin: dica-09.pdf
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-05/sex-T09.yaml
---

# Instagram

Você escreve a consulta começando pelo SELECT. O banco começa pelo FROM, e o SELECT roda quase no fim.

Essa ordem explica três erros comuns: o apelido que "não existe" no WHERE, o COUNT que não pode ir no WHERE e o filtro que apaga as linhas do LEFT JOIN.

Arrasta para ver. Salva para usar depois.

Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct.

#sql #backend #dotnet

# LinkedIn

Você escreve uma consulta começando pelo SELECT, mas o banco lê em outra ordem: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY e LIMIT.

Essa ordem explica erros que aparecem toda semana em code review: o apelido do SELECT que "não existe" no WHERE, o COUNT que não pode ir no WHERE e o filtro no WHERE que apaga as linhas que o LEFT JOIN tinha criado. Foi o que aconteceu com o Hugo no desafio desta semana.

É a ordem lógica: o otimizador pode executar de outro jeito, mas o resultado segue esta sequência. Quando uma consulta me surpreende, eu releio nessa ordem antes de mexer em qualquer coisa.

No documento, um passo por página.

#sql #backend #dotnet

# Texto alternativo

- dica-09-1.png: Slide 1 de 6: "A ordem em que o banco lê sua consulta. Você escreve começando pelo SELECT. O banco começa pelo FROM." Uma consulta SQL dos 10 clientes ativos com 3 pedidos ou mais, com a ordem de leitura ao lado de cada linha: FROM e JOIN 1, WHERE 2, GROUP BY 3, HAVING 4, SELECT 5, ORDER BY 6 e LIMIT 7.
- dica-09-2.png: Slide 2 de 6: "1. FROM e JOIN. O banco começa juntando as tabelas." O trecho FROM clientes c JOIN pedidos p ON p.cliente_id = c.id destacado. Antes de qualquer filtro, ele monta as linhas da junção: um cliente com 5 pedidos vira 5 linhas; ainda não existe contagem nem apelido.
- dica-09-3.png: Slide 3 de 6: "2. WHERE. Filtra linha por linha, antes de agrupar." Três exemplos: WHERE c.ativo funciona; WHERE pedidos >= 3 e WHERE COUNT(p.id) >= 3 dão erro, circulados em vermelho. O apelido pedidos ainda não existe e a contagem ainda não foi feita. Como roda depois do JOIN, um filtro na tabela da direita de um LEFT JOIN descarta as linhas com NULL. Nota: foi isso que tirou o Hugo do relatório na quarta.
- dica-09-4.png: Slide 4 de 6: "3 e 4. GROUP BY e HAVING. Agrupa as linhas e filtra os grupos." O trecho GROUP BY c.id, c.nome e HAVING COUNT(p.id) >= 3, com o HAVING destacado. Agora cada cliente é uma linha só e a contagem existe; filtro com COUNT, SUM ou AVG vai no HAVING, e o apelido do SELECT ainda não vale ali: repita a expressão.
- dica-09-5.png: Slide 5 de 6: "5, 6 e 7. SELECT, ORDER BY e LIMIT. O SELECT vem primeiro no texto, mas roda quase no fim." O trecho SELECT c.nome, COUNT(p.id) AS pedidos, ORDER BY pedidos DESC e LIMIT 10, com o ORDER BY destacado. Só aqui as colunas são calculadas e os apelidos nascem; por isso o ORDER BY já enxerga pedidos, e o LIMIT corta por último, depois de ordenar.
- dica-09-6.png: Slide 6 de 6: "Em resumo": 1, FROM e JOIN monta as linhas; 2, WHERE filtra linhas; 3, GROUP BY agrupa; 4, HAVING filtra grupos; 5, SELECT calcula colunas e apelidos; 6, ORDER BY ordena; 7, LIMIT corta. Nota pequena: é a ordem lógica; o otimizador pode executar de outro jeito, mas o resultado é sempre o desta ordem. Salve para usar depois.
