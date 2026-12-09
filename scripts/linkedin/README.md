# Respostas aos comentários do LinkedIn

Roteiro para ler e responder os comentários de um post do LinkedIn pelo Claude in Chrome,
gastando pouco: nada de capturas de tela e só os comentários novos.

1. **Chrome.** Confira os navegadores conectados (`list_connected_browsers`). Se a lista mudou
   desde a última vez, pergunte ao Matheus qual é o do computador em que ele está.
2. **Post.** O link vem do Buffer: `get_post` do post, campo `externalLink`. Abra numa aba nova.
3. **Ler.** Na `javascript_tool`, cole o conteúdo de `comentarios.js` e termine com
   `semAtalhos.iniciar(semAtalhos.pendentes)`. A chamada volta na hora; a leitura roda em
   segundo plano na página. A cada ~20 s, leia `semAtalhos.resultado` até não ser mais
   `rodando...` (`semAtalhos.mais()` traz o resto de uma lista longa). Vem uma linha por
   comentário que ainda não tem resposta do autor (respostas a você aparecem com `↳`).
   Se um nome aparecer de novo com um texto que você já respondeu, a pessoa só mudou o nome
   exibido: não responda de novo.
4. **Sugerir.** Só para os pendentes, no formato `Nome: resposta`. Quem é só para curtir vai
   numa linha. Tom leve e humano, primeira pessoa, sem diminutivos ("certinho", "rapidinho").
5. **Publicar**, só depois do "pode publicar" do Matheus, na mesma aba (sem recarregar):
   ```js
   semAtalhos.iniciar(semAtalhos.responder, [
     { para: "Nome Sobrenome", texto: "..." },
     { para: "Nome Sobrenome", trecho: "parte do comentário", texto: "..." } // quando a pessoa comentou mais de uma vez
   ])
   ```
   e leia `semAtalhos.resultado` como na leitura. Com `{ ensaio: true }` como último
   argumento, ele escreve, confere e apaga, sem enviar. Cada linha diz `publicado` ou o erro
   daquele comentário; se algo der errado no meio, confira com a leitura antes de reenviar.
   Nunca reenvie sem conferir.
6. Feche a aba.

O script só lê o texto visível dos comentários e clica em "Responder"; não guarda nada.
