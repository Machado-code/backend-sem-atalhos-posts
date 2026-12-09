// Comentários de um post do Instagram, lidos e respondidos pelo Claude in Chrome.
// Mesmo jeito de usar do scripts/linkedin/comentarios.js: na página do post
// (instagram.com/p/...), logada como @sematalhos.dev, cole este arquivo pela javascript_tool e
//   semAtalhosIG.iniciar(semAtalhosIG.pendentes)
//   semAtalhosIG.iniciar(semAtalhosIG.responder, [{ para: "usuario", texto: "..." }], { ensaio: true })
// e leia semAtalhosIG.resultado a cada ~20 s, até não ser mais "rodando...".
// pendentes(): carrega comentários e respostas e devolve só os que ainda não têm resposta da
//   conta depois deles. "AMOSTRA" fica de fora: quem responde é o NicoChat, no direct.
// responder(lista): para cada item, clica em "Responder" no comentário da pessoa (o Instagram
//   põe @usuario na caixa), escreve o texto e clica em Postar. Confere se a resposta apareceu.
// Só lê o texto visível dos comentários; não curte, não segue, não manda direct.
(() => {
  const CONTA = 'sematalhos.dev';
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const limpo = s => s.replace(/https?:\/\/\S+/g, '[link]').replace(/=/g, '＝').replace(/&/g, '＆').replace(/\s+/g, ' ').trim();
  const folhas = txt => [...document.querySelectorAll('[role="button"], button, span, div')]
    .filter(e => e.childElementCount === 0 && e.textContent.trim() === txt);
  const RUIDO = /^(\d[\d.]* curtidas?|Curtir|Responder|Ver tradução|Editado|Fixado|Autor|·|\d+\s*(s|min|h|d|sem|a))$/;

  // cada comentário tem um botão "Responder"; a caixa dele é o primeiro ancestral com o
  // link do usuário, o <time> e algumas linhas de texto
  const caixa = r => {
    let e = r;
    for (let i = 0; i < 12 && e; i++) {
      e = e.parentElement;
      if (e && e.querySelector('time') && e.querySelector('a[href^="/"]') && e.innerText.split('\n').length >= 3) return e;
    }
    return null;
  };

  const ler = () => {
    const vistos = new Set();
    return folhas('Responder').map(r => {
      const c = caixa(r);
      if (!c) return null;
      const links = [...c.querySelectorAll('a[href^="/"]')].map(a => a.getAttribute('href'));
      const usuario = (links[0] || '').replace(/\//g, '');
      const id = ((links.find(h => /\/c\/\d+/.test(h)) || '').match(/\/c\/(\d+)/) || [])[1] || usuario + '|' + c.innerText.slice(0, 80);
      if (vistos.has(id)) return null;
      vistos.add(id);
      const quando = new Date(c.querySelector('time').getAttribute('datetime') || 0).getTime();
      const linhas = c.innerText.normalize('NFKC').split('\n').map(s => s.trim()).filter(Boolean);
      const texto = linhas.filter(s => s !== usuario && !RUIDO.test(s)).join(' ');
      return { id, usuario, quando, texto, autor: usuario === CONTA, r, c };
    }).filter(Boolean);
  };

  // carrega tudo: "Carregar mais comentários" (ícone) e "Ver respostas (N)"; para em 2 min
  let carregado = 0;
  const carregar = async () => {
    if (carregado) return carregado;
    const fim = Date.now() + 120000;
    let antes = -1, iguais = 0;
    while (iguais < 3 && Date.now() < fim) {
      document.querySelectorAll('[aria-label="Carregar mais comentários"]').forEach(e => (e.closest('button,[role="button"]') || e).click());
      [...document.querySelectorAll('[role="button"], button, span')]
        .filter(e => e.childElementCount === 0 && /^Ver (todas as )?(\d+ )?respostas|^Ver respostas/.test(e.textContent.trim()))
        .forEach(e => e.click());
      await espera(1500);
      const n = folhas('Responder').length;
      iguais = n === antes ? iguais + 1 : 0;
      antes = n;
    }
    if (iguais >= 3) carregado = antes || -1; // -1: post sem comentários
    return antes;
  };

  let resto = [];
  const mais = () => {
    const parte = [];
    let tam = 0;
    while (resto.length && (tam + resto[0].length < 900 || !parte.length)) { tam += resto[0].length; parte.push(resto.shift()); }
    return parte.join('\n') + (resto.length ? `\n(faltam ${resto.length}: chame semAtalhosIG.mais())` : '');
  };

  const pendentes = async () => {
    await carregar();
    const itens = ler();
    const saida = itens.filter(i => !i.autor
      && !/^amostra\W*$/i.test(i.texto.trim())
      && !itens.some(r => r.autor && r.texto.startsWith('@' + i.usuario) && r.quando >= i.quando));
    resto = saida.map(i => `${i.usuario} [${new Date(i.quando).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo' })}]: ` + limpo(i.texto).slice(0, 300));
    const aviso = carregado ? '' : ' (ainda carregando: rode de novo)';
    return `${itens.length} comentários no post${aviso}, ${saida.length} sem resposta da conta\n` + mais();
  };

  const caixaTexto = () => document.querySelector('textarea[aria-label^="Adicione um comentário"]');

  const responder = async (lista, { ensaio = false } = {}) => {
    await carregar();
    if (!carregado) return 'ERRO os comentários não terminaram de carregar; rode de novo';
    const res = [];
    for (const { para, trecho, texto } of lista) {
      const alvos = ler().filter(i => i.usuario === para && !i.autor && (!trecho || i.texto.includes(trecho)));
      if (alvos.length !== 1) { res.push(`ERRO ${para}: ${alvos.length ? 'mais de um comentário, use "trecho"' : 'comentário não encontrado'}`); continue; }
      alvos[0].r.click();
      await espera(800);
      const ta = caixaTexto();
      if (!ta) { res.push(`ERRO ${para}: caixa de comentário não encontrada`); continue; }
      if (!ta.value.includes('@' + para)) { res.push(`ERRO ${para}: a caixa não marcou @${para}`); continue; }
      ta.focus();
      ta.setSelectionRange(ta.value.length, ta.value.length);
      document.execCommand('insertText', false, texto);
      await espera(400);
      const frag = texto.slice(0, 30);
      if (!ta.value.includes(frag)) { res.push(`ERRO ${para}: o texto não entrou na caixa`); continue; }
      let a = ta, publicar = null;
      for (let i = 0; i < 8 && a && !publicar; i++) {
        a = a.parentElement;
        publicar = a && [...a.querySelectorAll('[role="button"], button')].find(b => /^(Postar|Publicar)$/.test(b.textContent.trim()));
      }
      if (!publicar || publicar.getAttribute('aria-disabled') === 'true' || publicar.disabled) { res.push(`ERRO ${para}: botão Postar indisponível`); continue; }
      if (ensaio) {
        ta.focus(); ta.select(); document.execCommand('delete');
        res.push(`ensaio ok: ${para}`);
        continue;
      }
      publicar.click();
      await espera(3000);
      res.push(ler().some(i => i.autor && i.texto.includes(frag)) ? `publicado: ${para}` : `ERRO ${para}: publiquei, mas não achei a resposta no post`);
    }
    return res.join('\n');
  };

  const iniciar = (fn, ...args) => {
    window.semAtalhosIG.resultado = 'rodando...';
    fn(...args).then(r => { window.semAtalhosIG.resultado = r; }, e => { window.semAtalhosIG.resultado = 'ERRO ' + e.message; });
    return 'iniciado';
  };

  window.semAtalhosIG = { pendentes, mais, responder, iniciar, resultado: '' };
  return 'semAtalhosIG pronto';
})();
