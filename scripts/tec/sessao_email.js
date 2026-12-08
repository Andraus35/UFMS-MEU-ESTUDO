// Sessao do TEC Concursos por codigo enviado por e-mail (E138). Uso: TEC_EMAIL=<email> TEC_DIR=<pasta> node scripts/tec/sessao_email.js
// 1) pede UM codigo e espera <pasta>/code.txt (o codigo vem do e-mail, lido pelo conector Outlook; nunca impresso nem gravado no repositorio);
// 2) entra, confere /questoes/cadernos e aceita comandos de leitura em <pasta>/cmd/N.js (corpo async com `page` e `aceitar`), saida em N.out;
// 3) <pasta>/parar encerra. A sessao some ao fechar o navegador. So leitura: nunca clicar em RESOLVER QUESTAO.
const { chromium } = require('playwright');
const fs = require('fs');
const D = process.env.TEC_DIR || './tec_sessao/';  // pasta de trabalho (status.txt, code.txt, cmd/, parar)
const st = (s) => fs.writeFileSync(D + 'status.txt', s + '\n');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'pt-BR', viewport: { width: 1280, height: 900 } });
  const page = await ctx.newPage();
  const aceitar = async () => { try { await page.getByText('Aceitar todos', { exact: false }).first().click({ timeout: 4000 }); } catch (e) {} };
  try {
    await page.goto('https://www.tecconcursos.com.br/login-por-email', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await aceitar();
    const campo = page.locator('input[type=email], input[name=email], input[name=login]').first();
    await campo.fill(process.env.TEC_EMAIL, { timeout: 15000 });  // e-mail da conta do TEC: variavel de ambiente, nunca no repositorio
    await page.getByText('SOLICITAR CÓDIGO', { exact: false }).first().click({ timeout: 15000 });
    await sleep(3000);
    await page.screenshot({ path: D + 'apos_solicitar.png' });
    await page.goto('https://www.tecconcursos.com.br/login-por-email?entrarCodigo=true', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await aceitar();
    const ok = await page.locator('input[name=codigo]').count();
    st(ok ? 'AGUARDANDO_CODIGO' : 'SEM_CAMPO_CODIGO url=' + page.url());
    if (!ok) { await page.screenshot({ path: D + 'sem_campo.png' }); await sleep(600000); await b.close(); return; }
    const t0 = Date.now();
    while (!fs.existsSync(D + 'code.txt')) { if (Date.now() - t0 > 840000) { st('EXPIROU_SEM_CODIGO'); await b.close(); return; } await sleep(2000); }
    const codigo = fs.readFileSync(D + 'code.txt', 'utf8').trim();
    fs.unlinkSync(D + 'code.txt');
    await page.locator('input[name=codigo]').fill(codigo);
    try { await page.locator('button.btn-tec:has-text("ENTRAR")').first().click({ timeout: 8000 }); }
    catch (e) { await page.locator('input[name=codigo]').press('Enter'); }
    await sleep(4000);
    await page.goto('https://www.tecconcursos.com.br/questoes/cadernos', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await aceitar();
    const logado = !page.url().includes('/login');
    st(logado ? 'LOGADO url=' + page.url() : 'LOGIN_FALHOU url=' + page.url());
    if (!logado) { await page.screenshot({ path: D + 'login_falhou.png' }); await sleep(5000); await b.close(); return; }
    // laco de comandos de leitura: cmd/N.js (corpo de funcao async com `page`), saida em cmd/N.out
    const fim = Date.now() + 25 * 60000;
    while (Date.now() < fim) {
      for (const f of fs.readdirSync(D + 'cmd').filter(x => x.endsWith('.js')).sort()) {
        const n = f.slice(0, -3); const src = fs.readFileSync(D + 'cmd/' + f, 'utf8'); fs.unlinkSync(D + 'cmd/' + f);
        try { const fn = new (Object.getPrototypeOf(async function(){}).constructor)('page', 'aceitar', src); const r = await fn(page, aceitar); fs.writeFileSync(D + 'cmd/' + n + '.out', typeof r === 'string' ? r : JSON.stringify(r, null, 1)); }
        catch (e) { fs.writeFileSync(D + 'cmd/' + n + '.out', 'ERRO ' + String(e).slice(0, 500)); }
      }
      if (fs.existsSync(D + 'parar')) break;
      await sleep(1500);
    }
    st('ENCERRADO');
  } catch (e) { st('ERRO ' + String(e).slice(0, 300)); try { await page.screenshot({ path: D + 'erro.png' }); } catch (x) {} const t1 = Date.now(); while (!fs.existsSync(D + 'parar') && Date.now() - t1 < 600000) await sleep(2000); }
  await b.close();
})();
