// Desmarcar com flexibilidade e rodapé com 4 colunas iguais. Uso: node tests/painel/desmarcar_rodape.js
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../../docs/painel/PAINEL_ESTUDO_v11.html');
let fails=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fails++};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto(URL);await p.waitForTimeout(500);
// rodapé
const r=await p.evaluate(()=>{const t=[...document.querySelectorAll('.tab')].map(e=>e.getBoundingClientRect());return{n:t.length,w:t.map(x=>Math.round(x.width)),ov:document.documentElement.scrollWidth<=document.documentElement.clientWidth,wrap:[...document.querySelectorAll('.tab')].every(e=>e.scrollWidth<=e.clientWidth+1)}});
ok(r.n===4&&Math.max(...r.w)-Math.min(...r.w)<=1&&r.ov&&r.wrap,'rodapé: 4 colunas iguais, sem quebra de rótulo nem rolagem: '+JSON.stringify(r));
// acertos e erros com − (tirar um)
await p.click('#fAc');await p.click('#fAc');await p.click('#fEr');
ok(/3 feitas · 2 acertos/.test(await p.innerText('#fQ')),'conta 3 feitas, 2 acertos');
await p.click('#fAcM');ok(/2 feitas · 1 acertos/.test(await p.innerText('#fQ')),'tirar um acerto: 2 feitas, 1 acerto');
await p.click('#fErM');ok(/1 feitas · 1 acertos/.test(await p.innerText('#fQ')),'tirar um erro: 1 feita, 1 acerto');
ok(await p.isDisabled('#fErM'),'sem erros restantes o − de erro fica desativado');
await p.click('#fAcM');ok(/0 feitas · 0 acertos/.test(await p.innerText('#fQ'))&&await p.isDisabled('#fAcM'),'tirar o último acerto zera e desativa o −');
// concluir e desmarcar
await p.click('#fDone');
ok(await p.isVisible('#fUnmark')&&/Desmarcar:/.test(await p.innerText('#fUnmark')),'depois de Concluir aparece "Desmarcar: <tarefa>"');
const feitoAntes=await p.innerText('#doneTxt');
await p.click('#fUnmark');await p.waitForTimeout(100);
ok(await p.innerText('#doneTxt')!==feitoAntes&&!(await p.$('#fUnmark')),'Desmarcar reabre a tarefa e o botão some');
// duas conclusões, desmarcar só a última
await p.click('#fDone');await p.click('#fDone');
const n2=await p.innerText('#doneTxt');await p.click('#fUnmark');await p.waitForTimeout(100);
ok(await p.innerText('#doneTxt')!==n2,'desmarca a última concluída, preservando a anterior');
// dia concluído também oferece desmarcar
for(let i=0;i<12;i++){const d=await p.$('#fDone');if(!d)break;await d.click()}
ok(/Tudo marcado/.test(await p.innerText('#focus'))&&await p.isVisible('#fUnmark'),'cartão "Dia concluído" oferece Desmarcar');
// textos técnicos fora da tela
const txt=await p.evaluate(()=>document.body.innerText);
ok(!/sincronia|rodada|etapas|banco|rotina|agente|LLM/i.test(txt),'nenhum texto técnico visível na tela Hoje');
await p.click('#tab-mensagens');const t2=await p.evaluate(()=>document.body.innerText);
ok(!/sincronia|rodada|etapas|banco|rotina|agente|LLM/i.test(t2),'nenhum texto técnico visível na tela Mensagens: '+(t2.match(/sincronia|rodada|etapas|banco|rotina|agente|LLM/i)||[''])[0]);
await p.screenshot({path:process.env.SHOT||'/tmp/rod.png'});
ok(!errs.length,'sem erros de página '+errs.slice(0,2));await b.close();console.log(fails?'FALHAS '+fails:'TUDO OK');process.exit(fails?1:0)})();
