"""Mutantes do gate de validação entre lotes (E118): cada mutante precisa ser MORTO pelos testes. Exige o alvo commitado; restaura sempre o original."""
import subprocess
import sys

if subprocess.run(["git", "diff", "--quiet", "--", "scripts/lote_validacao_gate.py"]).returncode != 0:
    sys.exit("BLOQUEADO: o alvo tem alteração não commitada; commite antes de mutar")
ALVO='scripts/lote_validacao_gate.py'
MUT=[('estado[lid] in ("em_andamento", "validado"):\n                for d in x.get("depende_de")','estado[lid] in ():\n                for d in x.get("depende_de")'),
('if i > 0 and lotes[i - 1]["id"] not in (x.get("depende_de") or []):','if False:'),
('r.get("ci") == "success"','True'),
('_HEAD.fullmatch(str(r.get("head")))','True'),
('if len(em_andamento_global) > 1:','if False:'),
('if nomeados and nomeados != set(em_andamento_global):','if False:'),
('if em_andamento_global and not nomeados:','if False:'),
('if not (root / str(x.get("validacao_do_lote") or "-")).is_file():','if False:'),
('s.get("falha") != "fechada"','False'),
('if not saidas:','if False:'),
('(d.get("estado") != "respondida" or not str(d.get("resposta") or "").strip())','False'),
('all(ex.get(g["id"]) == "PASS" for g in gates)','True'),
('s.get("lote") == lid and not (root / str(s.get("gate_script") or "-")).is_file()','False')]
orig=open(ALVO,encoding='utf-8').read(); vivos=[]
try:
    for a,b in MUT:
        assert orig.count(a)==1,a
        open(ALVO,'w',encoding='utf-8').write(orig.replace(a,b,1))
        r=subprocess.run([sys.executable,'-m','unittest','tests.test_lote_validacao_gate'],capture_output=True,text=True)
        if r.returncode==0: vivos.append(a)
finally:
    open(ALVO,'w',encoding='utf-8').write(orig)
print(f"{len(MUT)} mutantes, {len(MUT)-len(vivos)} mortos, {len(vivos)} vivos"); [print('VIVO:', v) for v in vivos]
sys.exit(1 if vivos else 0)
