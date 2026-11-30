---
formato: anatomia
imagens: [dica-T01-1.png, dica-T01-2.png, dica-T01-3.png, dica-T01-4.png, dica-T01-5.png]
pdf_linkedin: dica-T01.pdf
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/exemplos/carrossel-T01-anatomia.yaml
---

# Instagram

Stack trace parece um muro de texto, mas dá para ler em 30 segundos. São 4 partes:

1. O tipo da exceção
2. A mensagem
3. A primeira linha do SEU projeto (arquivo e linha)
4. O que vem depois do último --->

Arrasta para o lado que eu mostro cada uma. Salva para usar no próximo erro.

#dotnet #csharp #backend

# LinkedIn

Quando um erro aparece, a reação comum é copiar o stack trace inteiro e colar numa busca. Dá para ser bem mais rápido.

Um stack trace tem 4 partes que importam: o tipo, a mensagem, a primeira linha do seu projeto e o que vem depois do último --->. No documento, uma por página.

#dotnet #csharp #backend

# Texto alternativo

- dica-T01-1.png: Slide 1 de 5: "Leia um stack trace em 30 segundos. Parece um muro de texto. São só 4 partes." Um stack trace de exemplo: DbUpdateException com uma PostgresException interna de chave duplicada em IX_Clientes_Email, passando por Npgsql, EF Core e ClienteService.cs, linha 42.
- dica-T01-2.png: Slide 2 de 5: "1 e 2. O tipo e a mensagem." A primeira linha do stack trace destacada: o tipo é a categoria do erro e o resto é a mensagem. Abaixo, tipos comuns: NullReferenceException, KeyNotFoundException, FormatException e DbUpdateException.
- dica-T01-3.png: Slide 3 de 5: "3. A primeira linha do SEU projeto." As linhas do .NET e das bibliotecas aparecem apagadas e a linha de ClienteService.cs, linha 42, aparece circulada em vermelho, com a nota "comece aqui".
- dica-T01-4.png: Slide 4 de 5: "4. O que vem depois do último --->." A exceção externa aparece apagada e a interna destacada: PostgresException 23505, chave duplicada em IX_Clientes_Email. A causa real é um e-mail repetido; no log, grave a exceção inteira.
- dica-T01-5.png: Slide 5 de 5: "Em 30 segundos": 1, tipo; 2, mensagem; 3, seu projeto (arquivo e linha); 4, último --->, a causa real. Só depois disso vale pesquisar, já sabendo o que perguntar.
