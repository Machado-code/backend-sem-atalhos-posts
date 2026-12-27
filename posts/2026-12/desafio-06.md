---
formato: desafio (pr)
imagem: desafio-06.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-06/seg-D03.yaml
---

# Instagram

Um foreach, um Remove e um programa que cai.

O PR é pequeno: percorre a lista de tarefas e tira as canceladas. Compila sem nenhum aviso e lê exatamente como a regra foi escrita.

Você aprovaria? Aprova ou pede mudança, e comenta o porquê. A resposta sai na quarta, com o cronômetro correndo.

#dotnet #csharp #backend

# LinkedIn

Um foreach, um Remove e um programa que cai.

O PR tem três linhas: percorre a lista de tarefas e remove as canceladas. Compila sem nenhum aviso, e o código lê exatamente como a regra foi escrita no card: para cada tarefa, se estiver cancelada, tira da lista.

É o tipo de limpeza que aparece em todo backend: tirar itens inválidos de um carrinho, sessões expiradas de um cache em memória, registros repetidos antes de salvar. Pequeno o bastante para ser aprovado pelo celular, entre uma reunião e outra.

Você aprovaria esse PR? Aprova ou pede mudança, e comenta o porquê. A resposta sai na quarta.

#dotnet #csharp #backend

Texto alternativo da imagem: Desafio da semana #6: "Você aprovaria esse PR?" PR #106, "Limpa as tarefas canceladas". Objetivo: tirar da lista as tarefas canceladas. O diff em C#: uma lista de tarefas com "estudar", "CANCELADA: bar" e "treinar"; entram as linhas foreach (var t in tarefas), if (t.StartsWith("CANCELADA")) e tarefas.Remove(t); no fim, Console.WriteLine com as tarefas separadas por vírgula. Abaixo: "Aprova ou pede mudança? Comenta o porquê."
