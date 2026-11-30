---
formato: bug-real
imagens: [bug-real-1.png, bug-real-2.png, bug-real-3.png, bug-real-4.png, bug-real-5.png]
pdf_linkedin: bug-real.pdf
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/exemplos/carrossel-bug-real.yaml
---

# Instagram

O cliente clicou uma vez e foi cobrado duas. Nenhum erro no log.

Um caso comum em API de pagamento, do sintoma à lição. Arrasta para ver.

#dotnet #csharp #backend

# LinkedIn

Um cliente clica em "Pagar" uma vez e o cartão é cobrado duas. O log não mostra nenhum erro.

É um caso comum quando a rede está lenta e o cliente tenta de novo. No documento: sintoma, investigação, causa, correção com chave de idempotência e a lição.

#dotnet #csharp #backend

# Texto alternativo

- bug-real-1.png: Slide 1 de 5: "O pedido que foi cobrado duas vezes. Um caso comum em API de pagamento." As etapas sintoma, investigação, causa, correção e lição; o cliente clicou em Pagar uma vez e foi cobrado duas.
- bug-real-2.png: Slide 2 de 5: "1. Sintoma." Duas linhas de log com POST /pedidos/981/pagar respondendo 201, com 822 ms de diferença, e nenhum erro registrado.
- bug-real-3.png: Slide 3 de 5: "2. Investigação." Com a rede lenta, o app reenviou a requisição depois de 800 ms sem resposta, mas a primeira não tinha falhado, só estava demorando.
- bug-real-4.png: Slide 4 de 5: "3 e 4. Causa e correção." A rota de pagamento não aceitava repetição segura. A correção recebe uma chave de idempotência no cabeçalho e, se o pagamento com essa chave já existe, devolve o resultado anterior em vez de cobrar de novo.
- bug-real-5.png: Slide 5 de 5: "Lição": rede lenta gera repetição; repetir não pode cobrar de novo, então operação com dinheiro precisa ser idempotente; log sem erro não é log sem problema.
