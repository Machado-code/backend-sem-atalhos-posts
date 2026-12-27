---
formato: reels-cronometro
video: resposta-06.mp4
video_linkedin: resposta-06-linkedin.mp4
capa: resposta-06-capa.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-06/qua-D03.yaml
---

# Instagram

Achou antes do cronômetro?

Resposta de segunda: eu pediria mudança. O programa cai com InvalidOperationException: "Collection was modified".

O foreach não aceita que a lista mude enquanto ele percorre. O Remove funciona, mas no passo seguinte o laço percebe a mudança e para tudo.

A correção mais limpa troca o laço inteiro por uma linha: tarefas.RemoveAll(t => t.StartsWith("CANCELADA")). Percorrer uma cópia, com ToList(), também resolve.

Esse tipo de detalhe é treinado no Guia 1 do Dev Raiz.

Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct.

#dotnet #csharp #backend

# LinkedIn

A resposta do desafio de segunda, em 25 segundos: eu pediria mudança.

O programa cai com InvalidOperationException, "Collection was modified". O foreach usa um enumerador que guarda a versão da lista; o Remove funciona e muda essa versão, e no passo seguinte o enumerador percebe e para tudo. Se o teste local não tiver nenhuma tarefa cancelada, o erro nem aparece; ele estoura com os dados de produção.

O caminho sem IA é o de sempre: rodar, ler a exceção inteira, pôr um breakpoint no laço e olhar a lista antes de mudar qualquer linha. A correção mais limpa troca o laço por uma linha, tarefas.RemoveAll(t => t.StartsWith("CANCELADA")). Percorrer uma cópia, com ToList(), também resolve.

Esse tipo de detalhe é treinado no Guia 1 do Dev Raiz.

Quanto tempo você levou para achar?

#dotnet #csharp #backend
