---
formato: resposta (Reels "cronômetro do bug")
semana: 2
desafio: D01
data: 2026-12-02
video: resposta-02.mp4                    # Instagram (Reels): final com "Comenta AMOSTRA"
video_linkedin: resposta-02-linkedin.mp4  # LinkedIn: final "Quanto tempo você levou para achar?"
capa: resposta-02-capa.png                # quadro de 18,8 s
fonte: resposta-02.html                   # cópia de posts/modelos/reels-cronometro.html
canais: [instagram, linkedin]
horarios: {instagram: "19:00", linkedin: "08:30"}
status: rascunho
---

# Instagram (quarta, 19h)

Achou antes do cronômetro?

int dividido por int dá int. 18 / 25 vira 0 antes de multiplicar por 100, e o double só entra depois, quando o estrago já foi feito. Por isso sai 0%.

A correção é converter antes de dividir: (double)aprovados / inscritos * 100, ou aprovados * 100.0 / inscritos.

Quer as primeiras páginas do Dev Raiz? Comente AMOSTRA que eu te mando no direct.

#dotnet #csharp #backend

# LinkedIn (quarta, 8h30)

Resposta do desafio de segunda: o código imprime "Aprovação: 0%".

Em C#, int dividido por int dá int, e a parte decimal é descartada. 18 / 25 vira 0 antes de multiplicar por 100; o double da variável só entra depois, quando o estrago já foi feito. O compilador não avisa porque não há nada inválido: o código faz exatamente o que foi escrito.

No trabalho, esse bug aparece em percentuais, médias e rateios, e passa despercebido porque o resultado parece possível: 0% numa turma ruim, 100% numa turma boa. A correção é converter antes de dividir: (double)aprovados / inscritos * 100, ou aprovados * 100.0 / inscritos.

No vídeo, o caminho que eu sigo sem IA: rodar, desconfiar da saída, pôr um breakpoint na conta e olhar o valor. Quanto tempo você levou para achar?

#dotnet #csharp #backend

# Descrição do vídeo (texto alternativo)

Reels vertical de 25 segundos, sem voz, com efeitos sonoros sintetizados. Título fixo "Compilou, rodou e mentiu." e um cronômetro correndo ("Ache o bug antes do cronômetro."). O código C# é digitado num editor (Program.cs, gerado com IA): int aprovados = 18; int inscritos = 25; double percentual = aprovados / inscritos * 100; e Console.WriteLine com $"Aprovação: {percentual}%". O dotnet run mostra "Aprovação: 0%". Um breakpoint na linha 4 mostra que aprovados / inscritos vale 0, e a expressão é circulada em vermelho. A correção "(double)" entra antes da divisão, o programa roda de novo e mostra "Aprovação: 72%"; o cronômetro para em "achado em 00:18". Tela final: "Sem IA. Só o método." Instagram: "Comenta AMOSTRA que eu te mando no direct o método em 5 passos para achar bugs assim." LinkedIn: "Quanto tempo você levou para achar? Conta nos comentários."

# Texto alternativo da capa

"Compilou, rodou e mentiu." com o selo "achado em 00:18" e "E você, achou antes?". No editor, a linha 4 já corrigida: (double)aprovados / inscritos * 100, com o "(double)" em amarelo; no terminal, "Aprovação: 72%" e o selo "certo". Legenda: "Converte antes de dividir. Agora, 72%."

# Conferência

- Escritório (outbox/2026-11-19-conferir-desafios-csharp.md): o trecho imprime "Aprovação: 0%" em .NET 8, 9 e 10, e a correção com 100.0 imprime "Aprovação: 72%".
- A correção com (double) dá o mesmo valor: 18.0 / 25 = 0,72; × 100 = 72 (double exato), impresso como "72".
- Linha mais longa do vídeo, já com a correção: 40 caracteres.
