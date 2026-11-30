---
formato: resposta
imagem: resposta-D04.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/exemplos/resposta-D04.yaml
---

# Instagram

Resposta: A) 0.

O == compara texto exatamente, maiúscula por maiúscula. "Ativo" e "ATIVO" não são "ativo".

#dotnet #csharp #backend

# LinkedIn

Resposta do desafio: A) 0.

Comparação de texto com == diferencia maiúsculas. Com StringComparison.OrdinalIgnoreCase, o resultado vira 2 ("inativo" continua fora).

Se o campo representa um estado, a melhor correção é tirar o texto da jogada: um enum.

#dotnet #csharp #backend

Texto alternativo da imagem: Resposta A) 0. O trecho de C# com a comparação x == "ativo" aparece destacado, com a nota de que "Ativo" e "ATIVO" não contam; abaixo, a correção com StringComparison.OrdinalIgnoreCase, que conta 2.
