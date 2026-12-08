// Comentários de um post do LinkedIn, lidos e respondidos pelo Claude in Chrome.
// Roda na página do post (linkedin.com/feed/update/...), já logada, pela
// ferramenta javascript_tool: cole este arquivo inteiro e, no fim, chame
//   await semAtalhos.pendentes()
//   await semAtalhos.responder([{ para: "Nome", texto: "..." }], { ensaio: true })
//
// pendentes(): carrega todos os comentários e respostas e devolve, em poucas
//   linhas, só os que ainda não têm resposta do autor do post depois deles.
// responder(lista, { ensaio }): para cada item, abre "Responder" no comentário
//   da pessoa (use "trecho" quando ela tiver mais de um comentário), escreve o
//   texto e envia. Com ensaio: true, escreve, confere e apaga, sem enviar.
//   Confere no fim se cada resposta apareceu no lugar certo.
// Não lê nem guarda nada além do texto visível dos comentários.
(() => {
  const OPCOES = 'button[aria-label^="Ver mais opções para o comentário de "]';
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const limpo = s => s
    .replace(/https?:\/\/\S+/g, '[link]')
    .replace(/=/g, '＝').replace(/&/g, '＆')
    .replace(/\s+/g, ' ').trim();

  const caixa = botao => {
    let e = botao;
    for (let i = 0; i < 8 && e; i++) {
      e = e.parentElement;
      if (e && e.innerText && e.innerText.length > 40 && e.querySelector('img')) return e;
    }
    return null;
  };
  const avatar = c => {
    const img = [...c.querySelectorAll('img')].find(i => i.getBoundingClientRect().width >= 24);
    return img ? img.getBoundingClientRect().left : 0;
  };
  const TEMPO = /^(agora|\d+\s*(s|min|h|d|sem|m|a))$/;
  const LIXO = /^(·|Seguir|Seguir .*|Autor|Premium|Usuário verificado|Exibir tradução|… mais|mais|\(editado\)|Responder|Gostei|\d+|\d+ reaç(ão|ões)|.*impressões)$/;

  const ler = () => {
    const itens = [...document.querySelectorAll(OPCOES)].map(b => {
      const c = caixa(b);
      if (!c) return null; // comentário ainda sem conteúdo na tela
      const nome = b.getAttribute('aria-label').replace('Ver mais opções para o comentário de ', '').replace(/\.$/, '');
      const linhas = c.innerText.split('\n').map(s => s.trim()).filter(Boolean);
      const autor = linhas.includes('Autor');
      const t = linhas.findIndex(s => TEMPO.test(s));
      const corpo = (t >= 0 ? linhas.slice(t + 1) : linhas).filter(s => !LIXO.test(s));
      // a primeira linha depois do tempo é o cargo da pessoa
      return { nome, autor, tempo: t >= 0 ? linhas[t] : '', texto: corpo.slice(1).join(' '), c, x: avatar(c) };
    }).filter(Boolean);
    const base = Math.min(...itens.map(i => i.x).filter(x => x > 0));
    let topo = null;
    itens.forEach(i => { i.resposta = i.x > base + 15; if (!i.resposta) topo = i; i.topo = topo; });
    return itens;
  };

  const carregar = async () => {
    let antes = -1, iguais = 0;
    for (let i = 0; i < 60 && iguais < 3; i++) {
      [...document.querySelectorAll('button, [role="button"]')]
        .filter(b => /^(Carregar mais comentários|Ver respostas anteriores|Ver mais respostas|Carregar mais respostas|Carregar respostas anteriores)/.test((b.innerText || '').trim()))
        .forEach(b => b.click());
      // a página rola dentro do <main>; chegar ao fim dele carrega os próximos comentários
      const rolagem = document.querySelector('main#workspace') || document.scrollingElement;
      rolagem.scrollTop = rolagem.scrollHeight;
      await espera(1500);
      const n = document.querySelectorAll(OPCOES).length;
      iguais = n === antes ? iguais + 1 : 0;
      antes = n;
    }
    return antes;
  };

  const pendentes = async () => {
    const total = await carregar();
    const itens = ler();
    const fios = new Map();
    itens.forEach(i => { if (!fios.has(i.topo)) fios.set(i.topo, []); fios.get(i.topo).push(i); });
    const saida = [];
    fios.forEach(fio => {
      const ultimo = fio.map(i => i.autor).lastIndexOf(true);
      fio.slice(ultimo + 1).filter(i => !i.autor).forEach(i => saida.push(i));
    });
    const linhas = saida.map(i =>
      (i.resposta ? `↳ ${i.nome} (no fio de ${i.topo.nome})` : i.nome) + ` [${i.tempo}]: ` + limpo(i.texto).slice(0, 300));
    return `${total} comentários no post, ${saida.length} sem resposta do autor\n` + linhas.join('\n');
  };

  const achar = (para, trecho) => {
    const itens = ler().filter(i => i.nome === para && !i.autor && (!trecho || i.texto.includes(trecho)));
    return itens.length === 1 ? itens[0] : itens.length ? `mais de um comentário de ${para}: use "trecho"` : `comentário de ${para} não encontrado`;
  };

  const respondido = (frag) => ler().some(i => i.autor && i.texto.includes(frag));

  const responder = async (lista, { ensaio = false } = {}) => {
    await carregar();
    const res = [];
    for (const { para, trecho, texto } of lista) {
      const alvo = achar(para, trecho);
      if (typeof alvo === 'string') { res.push(`ERRO ${alvo}`); continue; }
      const btn = [...alvo.c.querySelectorAll('button')].find(b => b.getAttribute('aria-label') === 'Responder');
      if (!btn) { res.push(`ERRO ${para}: sem botão Responder`); continue; }
      btn.scrollIntoView({ block: 'center' }); btn.click(); await espera(1500);
      const primeiro = para.split(' ')[0];
      const ed = [...document.querySelectorAll('div[contenteditable="true"]')]
        .filter(d => alvo.c.compareDocumentPosition(d) & Node.DOCUMENT_POSITION_FOLLOWING)
        .find(d => d.innerText.includes(primeiro));
      if (!ed) { res.push(`ERRO ${para}: caixa de resposta não abriu`); continue; }
      if (ed.innerText.trim().length > para.length + 3) { res.push(`ERRO ${para}: caixa já tinha texto`); continue; }
      ed.focus();
      const sel = getSelection(), r = document.createRange();
      r.selectNodeContents(ed); r.collapse(false); sel.removeAllRanges(); sel.addRange(r);
      document.execCommand('insertText', false, texto);
      await espera(400);
      const frag = texto.slice(0, 30);
      if (!ed.innerText.includes(frag)) { res.push(`ERRO ${para}: o texto não entrou na caixa`); continue; }
      let a = ed, enviar = null;
      for (let i = 0; i < 10 && a && !enviar; i++) {
        a = a.parentElement;
        enviar = a && [...a.querySelectorAll('button')].find(b => b.innerText.trim() === 'Responder');
      }
      if (!enviar || enviar.disabled) { res.push(`ERRO ${para}: botão de enviar indisponível`); continue; }
      if (ensaio) {
        ed.focus(); document.execCommand('selectAll'); document.execCommand('delete');
        res.push(`ensaio ok: ${para}`);
        continue;
      }
      enviar.click(); await espera(2500);
      res.push(respondido(frag) ? `publicado: ${para}` : `ERRO ${para}: enviei, mas não achei a resposta no post`);
      await espera(1000);
    }
    return res.join('\n');
  };

  window.semAtalhos = { pendentes, responder };
  return 'semAtalhos pronto';
})();
