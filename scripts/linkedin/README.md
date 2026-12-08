# Respostas aos comentários do LinkedIn

Roteiro para ler e responder os comentários de um post do LinkedIn pelo Claude in Chrome,
gastando pouco: nada de capturas de tela e só os comentários novos.

1. **Chrome.** Confira os navegadores conectados (`list_connected_browsers`). Se a lista mudou
   desde a última vez, pergunte ao Matheus qual é o do computador em que ele está.
2. **Post.** O link vem do Buffer: `get_post` do post, campo `externalLink`. Abra numa aba nova.
3. **Ler.** Na `javascript_tool`, cole o conteúdo de `comentarios.js` e termine com
   `await semAtalhos.pendentes()`. Volta uma linha por comentário que ainda não tem resposta
   do autor depois dele (respostas dentro de um fio aparecem com `↳`).
4. **Sugerir.** Só para os pendentes, no formato `Nome: resposta`. Quem é só para curtir vai
   numa linha. Tom leve e humano, primeira pessoa, sem diminutivos ("certinho", "rapidinho").
5. **Publicar**, só depois do "pode publicar" do Matheus, com a lista aprovada:
   ```js
   await semAtalhos.responder([
     { para: "Nome Sobrenome", texto: "..." },
     { para: "Nome Sobrenome", trecho: "parte do comentário", texto: "..." } // quando a pessoa comentou mais de uma vez
   ])
   ```
   Com `{ ensaio: true }` no segundo argumento, ele escreve, confere e apaga, sem enviar.
   No fim, cada linha diz `publicado` ou o erro daquele comentário.
   A `javascript_tool` corta cada chamada em 45 s, então: uma função por chamada, `pendentes()`
   antes de `responder()` na mesma aba (ela deixa os comentários carregados) e no máximo
   6 respostas por vez (com mais, divida em lotes na mesma aba, sem recarregar a página).
   Se uma chamada estourar o tempo, o script continua rodando na página: antes de repetir,
   espere uns 20 s e confira com `pendentes()` o que já saiu. Nunca reenvie sem conferir.
6. Feche a aba.

O script só lê o texto visível dos comentários e clica em "Responder"; não guarda nada.
