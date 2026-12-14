// Testes da S1b do painel-anexos: tela Mensagens (critérios 27 a 35, 40). Uso: node tests/painel/mensagens_s1b.js
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../../docs/painel/PAINEL_ESTUDO_v11.html');
let fails=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fails++};
const mock=()=>{window.__store={};window.__err={};window.__emit={};window.__fail=false;
 const col=(n)=>({onSnapshot:(cb,err)=>{window.__err[n]=err;const emit=()=>cb({docs:Object.keys(window.__store).filter(k=>k.startsWith(n+'/')).map(k=>({id:k.slice(n.length+1),data:()=>window.__store[k]}))});window.__emit[n]=emit;emit();}});
 window.claude={use:async(k)=>{if(k==='db')return{collection:col,doc:(p)=>({set:async(v)=>{if(window.__fail)throw new Error('x');window.__store[p]=JSON.parse(JSON.stringify(v));const c=p.split('/')[0];if(window.__emit[c])window.__emit[c]()},delete:async()=>{delete window.__store[p]}})};
  if(k==='assets')return{upload:async(b)=>({id:'a1'})};return null}};};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.addInitScript(mock);await p.goto(URL);await p.waitForTimeout(600);
// 27 abas
const tabs=await p.evaluate(()=>[...document.querySelectorAll('.tab')].map(t=>t.textContent.replace(/\d+$/,'').trim()));
ok(JSON.stringify(tabs)==='["Hoje","Mensagens","Desempenho","Plano"]'&&!await p.$('#tab-revisoes')&&!await p.$('#tab-arquivos'),'27: menu Hoje, Mensagens, Desempenho, Plano; sem Revisões nem Arquivos: '+JSON.stringify(tabs));
// 33 cartão de revisões na aba Hoje, selo no ícone de Hoje
ok(await p.evaluate(()=>/revisões/i.test(document.querySelector("#hojeRev").innerText)&&!!document.querySelector('#tab-hoje #rvBadge')),'33: cartão Revisões na aba Hoje e selo de atrasadas no ícone de Hoje');
// 28
await p.click('#tab-mensagens');
ok(await p.evaluate(()=>document.querySelector('#msg-coach').getAttribute('aria-pressed')==='true'&&document.querySelector('#msg-tutor').getAttribute('aria-pressed')==='false')&&await p.isVisible('#msgText')&&await p.isVisible('#arqPick')&&await p.isVisible('#msgSend')&&await p.isVisible('.tabs'),'28: seletor Coach|Tutor (Coach aberto), campo, clipe, Enviar e menu visíveis');
// 40
ok(/Nenhuma mensagem ainda/.test(await p.innerText('#msgThread'))&&/O Coach e o Tutor respondem de manhã cedo, à tarde e à noite/.test(await p.innerText('#msgThread')),'40: conversa vazia com aviso de próxima rodada');
// 29
const msg=()=>p.innerText('#arqMsg');
await p.fill('#msgText','Travei em Raciocínio Lógico hoje.');await p.click('#msgSend');await p.waitForTimeout(300);
let st=await p.evaluate(()=>window.__store);let ms=Object.values(st).filter(v=>v.de==='estudante'&&v.texto);
ok(ms.length===1&&ms[0].para==='coach'&&ms[0].texto==='Travei em Raciocínio Lógico hoje.'&&ms[0].criadoEm&&ms[0].lida===true,'29: grava mensagens/<id> com de, para, texto, criadoEm, lida');
ok(/Travei em Raciocínio Lógico hoje\./.test(await p.innerText('#msgThread'))&&/Aguardando resposta/.test(await p.innerText('#msgThread'))&&/\d\d\/\d\d/.test(await p.innerText('#msgThread')),'29: balão com data e hora e "Aguardando resposta"');
await p.evaluate(()=>{document.querySelector('#msgText').value='a'.repeat(2000)});await p.click('#msgSend');await p.waitForTimeout(300);
const n2000=await p.evaluate(()=>Object.keys(window.__store).filter(k=>k.startsWith('mensagens/')).length);
await p.evaluate(()=>{document.querySelector('#msgText').value='a'.repeat(2001)});await p.click('#msgSend');await p.waitForTimeout(200);
const n2001=await p.evaluate(()=>Object.keys(window.__store).filter(k=>k.startsWith('mensagens/')).length);
ok(n2000===2&&n2001===2&&/Recado grande demais \(máximo 2000 letras\)/.test(await msg()),'29: 2000 letras enviado; 2001 recusado com a mensagem');
await p.evaluate(()=>{document.querySelector('#msgText').value='   '});await p.click('#msgSend');await p.waitForTimeout(200);
ok(await p.evaluate(()=>Object.keys(window.__store).filter(k=>k.startsWith('mensagens/')).length)===2,'29: só espaços não envia');
// 30 Tutor
await p.evaluate(()=>{document.querySelector('#msgText').value=''});await p.click('#msg-tutor');
ok(/Nenhuma mensagem ainda/.test(await p.innerText('#msgThread'))&&!/Travei/.test(await p.innerText('#msgThread')),'30: conversa do Tutor não mostra as do Coach');
await p.click('#msg-coach');
// 32 resposta -> Respondida ; 31 chegada e selo
await p.evaluate(()=>{window.__store['mensagens/2099-01-01-000000-aaaaaa']={de:'coach',para:'estudante',texto:'Comece pela revisão de tarde.',criadoEm:new Date(Date.now()+5000).toISOString(),lida:false};window.__emit.mensagens();});await p.waitForTimeout(300);
const badge=await p.evaluate(()=>({h:document.querySelector('#msgBadge').hidden,t:document.querySelector('#msgBadge').textContent}));
// ao receber com a conversa aberta, ela é marcada como lida; para testar o selo, abrir outra aba antes
await p.click('#tab-hoje');await p.evaluate(()=>{window.__store['mensagens/2099-01-01-000001-bbbbbb']={de:'tutor',para:'estudante',texto:'Revise Inglês.',criadoEm:new Date(Date.now()+9000).toISOString(),lida:false};window.__emit.mensagens();});await p.waitForTimeout(300);
const b2=await p.evaluate(()=>({h:document.querySelector('#msgBadge').hidden,t:document.querySelector('#msgBadge').textContent}));
ok(b2.h===false&&b2.t==='1','31: selo de não lidas no ícone de Mensagens com o Tutor escrevendo: '+JSON.stringify(b2));
await p.click('#tab-mensagens');await p.click('#msg-tutor');await p.waitForTimeout(400);
const lidas=await p.evaluate(()=>({t:window.__store['mensagens/2099-01-01-000001-bbbbbb'].lida,h:document.querySelector('#msgBadge').hidden}));
ok(lidas.t===true&&lidas.h===true,'31: ao abrir a conversa, a mensagem vira lida e o selo some');
await p.click('#msg-coach');
const t32=await p.innerText('#msgThread');
ok(/Comece pela revisão de tarde\./.test(t32)&&/Coach/.test(t32)&&/Respondida/.test(t32),'31/32: balão do Coach e o recado anterior passa a "Respondida"');
// 35 composer preservado
await p.fill('#msgText','rascunho em andamento');await p.focus('#msgText');
await p.evaluate(()=>{window.__store['mensagens/2099-01-01-000002-cccccc']={de:'coach',para:'estudante',texto:'Outra dica.',criadoEm:new Date(Date.now()+20000).toISOString(),lida:false};window.__emit.mensagens();});await p.waitForTimeout(300);
ok(await p.evaluate(()=>document.querySelector('#msgText').value==='rascunho em andamento'&&document.activeElement.id==='msgText'),'35: texto digitado e foco ficam quando chega mensagem nova');
// 34 erro de carga
await p.evaluate(()=>{window.__err.mensagens&&window.__err.mensagens()});await p.waitForTimeout(100);
ok(/Não consegui salvar\. Tente de novo\./.test(await msg()),'34: erro da coleção mostra "Não consegui salvar. Tente de novo."');
await p.evaluate(()=>{window.__fail=true;document.querySelector('#msgText').value='não vai';});const antes=await p.evaluate(()=>Object.keys(window.__store).length);await p.click('#msgSend');await p.waitForTimeout(300);
ok(/Não consegui salvar\. Tente de novo\./.test(await msg())&&!/não vai/.test(await p.innerText('#msgThread')),'34: falha de gravação não mostra o recado como enviado');
ok(!errs.length,'sem erros de página '+errs.slice(0,2));
await p.screenshot({path:process.env.SHOT||'/tmp/msg.png'});await b.close();console.log(fails?'FALHAS '+fails:'TUDO OK');process.exit(fails?1:0)})();
