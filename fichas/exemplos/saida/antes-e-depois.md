---
formato: antes-e-depois
imagens: [antes-e-depois-1.png, antes-e-depois-2.png]
pdf_linkedin: antes-e-depois.pdf
canais: [instagram, linkedin]
status: rascunho
ficha: fichas/exemplos/carrossel-antes-e-depois.yaml
---

# Instagram

Somar texto dentro de um foreach funciona, mas cria uma string nova a cada volta.

Arrasta para ver o jeito certo, e quando usar cada um.

#dotnet #csharp #backend

# LinkedIn

Concatenar texto num laço funciona e passa no review. Em listas grandes, vira um problema de memória e tempo.

No documento, o antes e depois, e quando faz sentido usar StringBuilder.

#dotnet #csharp #backend

# Texto alternativo

- antes-e-depois-1.png: Slide 1 de 2: "Concatenar texto num laço." Antes: um foreach somando nome e vírgula numa string, que cria uma string nova a cada volta. Depois: string.Join com vírgula, numa passada só e sem a vírgula sobrando no fim.
- antes-e-depois-2.png: Slide 2 de 2: "E quando precisa de laço?" Um StringBuilder recebendo cada nome com Append e virando texto no fim com ToString; ele cresce no mesmo lugar, sem copiar tudo a cada volta.
