---
formato: reels-cronometro
video: resposta-04.mp4
video_linkedin: resposta-04-linkedin.mp4
capa: resposta-04-capa.png
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/2026-12/semana-04/qua-D17.yaml
---

# Instagram

Achou antes do cronômetro?

Resposta de segunda: B) 31. São 28 caracteres, mas em UTF-8 "á", "à" e "ã" ocupam 2 bytes cada.

O Content-Length do HTTP é em bytes. Com o Length do texto, o cliente para de ler 3 bytes antes e o "mão!" chega cortado, com um caractere quebrado no fim.

Esse é um dos detalhes que o Guia 4 treina. O link está no perfil.

Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct.

#dotnet #csharp #backend

# LinkedIn

A resposta do desafio de segunda, em 25 segundos: B) 31.

Em UTF-8, letras sem acento ocupam 1 byte, mas "á", "à" e "ã" ocupam 2 cada: são 28 caracteres e 31 bytes. O Content-Length do HTTP é em bytes. Com o Length do texto no cabeçalho, o cliente para de ler 3 bytes antes do fim e o "mão!" chega como "m" e um caractere quebrado.

O caminho sem IA é o de sempre: rodar, desconfiar do número, pôr um breakpoint e olhar o valor antes de mudar qualquer linha. A correção é medir os bytes que vão de fato para a rede, com o tamanho do array de bytes ou com Encoding.UTF8.GetByteCount.

Esse é um dos detalhes que o Guia 4 treina. https://sematalhos.dev.br

Quanto tempo você levou para achar?

#dotnet #csharp #backend
