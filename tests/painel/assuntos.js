// Matéria em destaque e assunto oculto, com botão para expandir. Uso: node tests/painel/assuntos.js
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../../docs/painel/PAINEL_ESTUDO_v11.html');
let fails=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fails++};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto(URL);await p.waitForTimeout(500);
const pt=await p.evaluate(()=>['Raciocínio Lógico: tabela-verdade, equivalências e negação','Resolução 430, parte A','Prática · Resolução 430, parte A','Lei 8.112: provimento','Inglês · 2 questões','Prática mista','Interpretação de texto','Revisão 1 dia · Específicos','Inglês: verbos, conectivos e leitura'].map(n=>{const r=partes(n);return r.curto+'|'+r.ass}));
ok(pt[0]==='Raciocínio Lógico|tabela-verdade, equivalências e negação','RL: só a matéria; assunto oculto: '+pt[0]);
ok(pt[1]==='Específicos|Resolução 430, parte A'&&pt[2]==='Prática · Específicos|Resolução 430, parte A'&&pt[3]==='Legislação|Lei 8.112: provimento'&&pt[8]==='Inglês|verbos, conectivos e leitura','Específicos, Legislação e Inglês: '+JSON.stringify(pt));
ok(pt[4]==='Inglês · 2 questões|'&&pt[5]==='Prática mista|'&&pt[6]==='Interpretação de texto|'&&pt[7].endsWith('|'),'itens sem assunto ficam como estão');
// cartão de foco: matéria no título, assunto oculto, botão expande
const h2=await p.evaluate(()=>{const e=document.querySelector('#focus h2');return{t:e.innerText,v:!!e.querySelector('.ass')&&!e.querySelector('.ass').hidden}});
ok(/^Específicos/.test(h2.t.trim())&&!/Resolução 430/.test(h2.t.replace(/\s+/g,' '))&&!h2.v,'cartão de foco mostra só "Específicos" e oculta o assunto: '+JSON.stringify(h2.t));
await p.click('#focus h2 .mat');
ok(/Resolução 430, parte A/.test(await p.innerText('#focus h2'))&&await p.getAttribute('#focus h2 .mat','aria-expanded')==='true','toque na matéria mostra o assunto');
await p.click('#focus h2 .mat');ok(!/Resolução 430/.test(await p.innerText('#focus h2')),'segundo toque oculta de novo');
// agenda: matéria; expandir mantém após re-render
const nm=await p.evaluate(()=>[...document.querySelectorAll('#agenda .nm')].slice(0,2).map(e=>e.innerText.replace(/\s+/g,' ').trim()));
ok(nm.every(t=>!/parte A|tabela-verdade/.test(t)),'agenda lista só as matérias: '+JSON.stringify(nm));
await p.click('#agenda .nm .mat');await p.click('#fAc');
ok(await p.evaluate(()=>/Resolução 430|tabela-verdade/.test(document.querySelector('#agenda .nm').innerText)),'o assunto aberto continua aberto depois de atualizar a tela');
// acessibilidade: nome completo no rótulo da caixa de marcar
ok(await p.evaluate(()=>/Resolução 430|tabela-verdade/.test(document.querySelector('#agenda .chk').getAttribute('aria-label'))),'caixa de marcar mantém o nome completo para leitor de tela');
// justificado
const ju=await p.evaluate(()=>({m:getComputedStyle(document.querySelector('.meta')).textAlign,b:getComputedStyle(document.querySelector('.btn')).textAlign,ov:document.documentElement.scrollWidth<=document.documentElement.clientWidth}));
ok(ju.m==='justify'&&ju.b==='center'&&ju.ov,'texto justificado; botões centralizados; sem rolagem horizontal: '+JSON.stringify(ju));
ok(!errs.length,'sem erros de página '+errs.slice(0,2));
await p.screenshot({path:process.env.SHOT||'/tmp/ass.png'});await b.close();console.log(fails?'FALHAS '+fails:'TUDO OK');process.exit(fails?1:0)})();
