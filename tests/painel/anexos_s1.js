// Testes da S1 do painel-anexos, agora na tela Mensagens (critérios 1 a 12, 14, 22). Uso: node tests/painel/anexos_s1.js
// Requer o pacote `playwright` com Chromium. Banco e armazenamento de arquivos simulados em memória.
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../../docs/painel/PAINEL_ESTUDO_v11.html');
let fails=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fails++};
const mock=()=>{window.__store={};window.__subs=[];window.__fail=false;window.__up=[];
 const col=(n)=>({onSnapshot:(cb)=>{window.__subs.push(n);const emit=()=>cb({docs:Object.keys(window.__store).filter(k=>k.startsWith(n+'/')).map(k=>({id:k.slice(n.length+1),data:()=>window.__store[k]}))});window.__emit=window.__emit||{};window.__emit[n]=emit;emit();}});
 window.claude={use:async(k)=>{if(k==='db')return{collection:col,doc:(p)=>({set:async(v)=>{if(window.__fail)throw new Error('x');window.__store[p]=JSON.parse(JSON.stringify(v));if(window.__emit&&window.__emit[p.split('/')[0]])window.__emit[p.split('/')[0]]()},delete:async()=>{delete window.__store[p]}})};
  if(k==='assets')return{upload:async(b)=>{const id='asset'+window.__up.length;window.__up.push({id,size:b.size});return{id}}};return null}};};
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:390,height:844}});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.addInitScript(mock);await p.goto(URL);await p.waitForTimeout(600);await p.click('#tab-mensagens');
const msg=()=>p.innerText('#arqMsg');const list=()=>p.innerText('#msgThread');
const pick=(name,size,body)=>p.setInputFiles('#arqFile',{name,mimeType:'text/csv',buffer:Buffer.from(body!==undefined?body:'a'.repeat(size))});
// 8 estado vazio
ok(/Nenhuma mensagem ainda/.test(await list())&&await p.isVisible('#arqPick')&&await p.isVisible('#msgText'),'8: conversa vazia, campo de recado e clipe');
// 14 aviso
ok(/Não envie texto de questão do TEC/.test(await p.innerText('#p-mensagens')),'14: aviso fixo ao lado do Enviar');
// 4 a conversa define o agente
await pick('notas.csv',3000,'materia,feitas,acertos\nX,1,1\n');ok(/notas\.csv/.test(await p.innerText('#arqName'))&&await p.isVisible('#arqDia'),'4: arquivo escolhido aparece com o seletor de dia');
// 1 e 2: pequeno, Coach, 15/12
await p.selectOption('#arqDia','2026-12-15');await p.click('#msgSend');await p.waitForTimeout(300);
const st=await p.evaluate(()=>window.__store);const ids=Object.keys(st).filter(k=>k.startsWith('anexos/'));const a=st[ids[0]];
ok(ids.length===1&&a.nome==='notas.csv'&&a.tipo==='csv'&&a.dia==='2026-12-15'&&JSON.stringify(a.para)==='["coach"]'&&a.bytes>0&&a.criadoEm&&Array.isArray(a.lidoPor)&&a.removido===false,'1: grava anexos/<id> com nome, tipo, dia, para, bytes, criadoEm, lidoPor, removido');
const cid=ids[0].replace('anexos/','corpos/');ok(st[cid]&&/materia,feitas,acertos/.test(st[cid].csv)&&!st[ids[0]].csv,'2: CSV pequeno em linha em corpos/<id>; metadados sem corpo');
const ms=Object.entries(st).filter(([k])=>k.startsWith('mensagens/')).map(([,v])=>v);ok(ms.length===1&&ms[0].anexoId===ids[0].replace('anexos/','')&&ms[0].de==='estudante'&&ms[0].para==='coach','1: mensagem do estudante com anexoId para a conversa aberta (Coach)');
ok(/notas\.csv/.test(await list())&&/15\/12/.test(await list())&&/Aguardando leitura/.test(await list()),'1: balão com nome, dia e "Aguardando leitura"');
ok(!(await p.evaluate(()=>window.__subs)).includes('corpos'),'1b: só a coleção de metadados é assinada: '+JSON.stringify(await p.evaluate(()=>window.__subs)));
ok(/^20\d\d-\d\d-\d\d-\d{6}-[a-z0-9]{6}$/.test(ids[0].replace('anexos/','')),'porta 1: id AAAA-MM-DD-hhmmss-aleatório6');
// 3 limites
await pick('grande.csv',10485761);await p.click('#msg-tutor');await p.click('#msgSend');await p.waitForTimeout(200);
const cnt=()=>p.evaluate(()=>Object.keys(window.__store).filter(k=>/^(anexos|corpos|mensagens)\//.test(k)).length);const before=await cnt();
ok(/Arquivo acima de 10 MB/.test(await msg()),'3: 10 485 761 bytes recusado com a mensagem');
ok(before===3&&(await cnt())===3,'3: nada gravado na recusa (anexo, corpo e mensagem continuam 3)');
// 6 e 3 (limite exato) via assets
await pick('limite.csv',10485760);await p.click('#msgSend');await p.waitForTimeout(1500);
const st2=await p.evaluate(()=>({s:window.__store,u:window.__up}));const big=Object.keys(st2.s).filter(k=>k.startsWith('corpos/')&&st2.s[k].assetId);
ok(big.length===1&&st2.u.length===1&&st2.u[0].size===10485760&&!st2.s[big[0]].csv,'3/6: 10 485 760 bytes aceito e enviado a assets; corpo guarda assetId e não o csv');
// 2 limite do corte: 150 KB em linha, 150 KB+1 em asset
const cut=await p.evaluate(()=>[PA.planoCorpo('a'.repeat(153600)).onde,PA.planoCorpo('a'.repeat(153601)).onde,PA.planoCorpo('é'.repeat(80000)).onde]);
ok(JSON.stringify(cut)==='["linha","asset","asset"]','2/6: corte em 150 KB medido em bytes UTF-8: '+JSON.stringify(cut));
// 5 tipos
const tipos=await p.evaluate(()=>['foto.png','NOTAS.CSV','x.xlsx','y.pdf','sem_extensao'].map(n=>PA.validarArquivo({name:n,size:10}).erro||'ok'));
ok(tipos[0]==='Arquivo não aceito. Envie um CSV.'&&tipos[1]==='ok'&&/envie o arquivo em CSV/.test(tipos[2])&&/envie o arquivo em CSV/.test(tipos[3])&&tipos[4]==='Arquivo não aceito. Envie um CSV.','5: PNG recusado; NOTAS.CSV aceito; Excel e PDF adiados com aviso: '+JSON.stringify(tipos));
// 7 visibilidade
const vis=await p.evaluate(()=>{const A=(o)=>Object.assign({removido:false,para:['coach'],dia:'2026-12-15'},o);const H='2026-12-15',O='2026-12-14';return[PA.visivelParaAgente(A({}),'coach',H,O),PA.visivelParaAgente(A({}),'tutor',H,O),PA.visivelParaAgente(A({dia:'geral'}),'coach',H,O),PA.visivelParaAgente(A({dia:'2026-12-14'}),'coach',H,O),PA.visivelParaAgente(A({dia:'2026-12-13'}),'coach',H,O),PA.visivelParaAgente(A({removido:true}),'coach',H,O)]});
ok(JSON.stringify(vis)==='[true,false,true,true,false,false]','7: regra de visibilidade (hoje, ontem, geral; outro agente e removido ficam de fora): '+JSON.stringify(vis));
// 22 estado
const es=await p.evaluate(()=>[PA.estadoAnexo({lidoPor:[]}),PA.estadoAnexo({lidoPor:['coach']}),PA.estadoAnexo({lidoPor:['coach','tutor']})]);
ok(es[0]==='Aguardando leitura'&&es[1]==='Lido pelo Coach'&&es[2]==='Lido pelo Coach e Tutor','22: estados Aguardando leitura / Lido pelo Coach');
// 9 exclusão com confirmação
await p.click('#msg-coach');await p.click('#msgThread button[aria-label="Excluir notas.csv"]');const t1=await p.innerText('#msgThread');const still=await p.evaluate(()=>Object.keys(window.__store).filter(k=>k.startsWith('anexos/')&&!window.__store[k].removido).length);
ok(/Confirmar exclusão/.test(t1)&&/notas\.csv/.test(t1)&&still>=1,'9: um toque pede confirmação e o anexo continua');
await p.click('#msgThread button[aria-label="Excluir notas.csv"]');await p.waitForTimeout(300);
const af=await p.evaluate(()=>({l:document.querySelector('#msgThread').innerText,a:Object.entries(window.__store).filter(([k])=>k.startsWith('anexos/')).map(([k,v])=>v.nome+':'+v.removido),c:Object.keys(window.__store).filter(k=>k.startsWith('corpos/')).length}));
ok(/Arquivo removido/.test(af.l)&&af.a.includes('notas.csv:true'),'9: segundo toque marca removido:true e o balão passa a "Arquivo removido"');
// 10 falha de gravação
await p.evaluate(()=>{window.__fail=true});await pick('falha.csv',2000,'a,b\n1,2\n');await p.click('#msgSend');await p.waitForTimeout(300);
ok(/Não consegui salvar\. Tente de novo\./.test(await msg())&&!/falha\.csv/.test(await list()),'10: falha no banco mostra "Não consegui salvar. Tente de novo." e não lista como enviado');
await p.evaluate(()=>{window.__fail=false});
// 11 layout 390 px
const lay=await p.evaluate(()=>{const d=document.documentElement;const bs=[...document.querySelectorAll('#p-mensagens button,#p-mensagens select')].filter(e=>e.offsetParent);const g=document.querySelector('#msgSend');const c=getComputedStyle(g);return{sw:d.scrollWidth,cw:d.clientWidth,min:Math.min(...bs.map(e=>e.getBoundingClientRect().height)),col:c.color,w:c.fontWeight}});
ok(lay.sw<=lay.cw&&lay.min>=40&&lay.col==='rgb(255, 255, 255)'&&+lay.w>=700,'11: sem rolagem horizontal em 390 px; controles altos; Enviar com letras brancas em negrito '+JSON.stringify(lay));
// 12 sem GitHub nem rede
const src=require('fs').readFileSync(path.resolve(__dirname,'../../docs/painel/PAINEL_ESTUDO_v11.html'),'utf8');
ok(!/github/i.test(src)&&!/fetch\(/.test(src)&&!/XMLHttpRequest/.test(src),'12: o painel não tem chamada ao GitHub nem fetch/XHR');
ok(!errs.length,'sem erros de página '+errs.slice(0,2));
await p.screenshot({path:process.env.SHOT||'/tmp/arq.png'});await b.close();console.log(fails?'FALHAS '+fails:'TUDO OK');process.exit(fails?1:0)})();
