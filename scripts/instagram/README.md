# Respostas aos comentários do Instagram

Mesmo roteiro do LinkedIn (`scripts/linkedin/README.md`), com `comentarios.js` desta pasta e o
objeto `semAtalhosIG`:

1. **Chrome.** O perfil "Sem Atalhos" (logado no @sematalhos.dev). Confira no topo da página
   inicial que a conta ativa é `sematalhos.dev`; se for outra, pare.
2. **Post.** O link vem do Buffer: `get_post`, campo `externalLink`.
3. **Ler.** Cole `comentarios.js` na `javascript_tool` e termine com
   `semAtalhosIG.iniciar(semAtalhosIG.pendentes)`; leia `semAtalhosIG.resultado` a cada ~20 s.
   Cada linha traz o usuário, a data e o comentário. Comentários "AMOSTRA" ficam de fora
   (o NicoChat responde no direct).
4. **Sugerir** como no LinkedIn: tom leve, primeira pessoa, sem diminutivos, sem devolver
   pergunta, deixando a conversa aberta.
5. **Publicar**, só com o "aprovo" do Matheus:
   `semAtalhosIG.iniciar(semAtalhosIG.responder, [{ para: "usuario", texto: "..." }])`.
   O Instagram já põe `@usuario` na caixa; o script escreve o texto, clica em "Postar" e
   confere. `{ ensaio: true }` escreve, confere e apaga, sem postar.
6. Feche a aba.
