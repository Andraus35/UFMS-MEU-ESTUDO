"""Mutantes dos gates do fluxo estudo/revisão (B9B, E118): cada mutante precisa ser MORTO por tests/test_fluxo_revisao.py. Exige o alvo commitado; restaura sempre o original."""
import subprocess
import sys

ALVO = "scripts/fluxo_revisao.py"
TESTE = "tests.test_fluxo_revisao"
MUT = [
    ('_data(due) <= hoje', '_data(due) < hoje'),
    ('    if vencidos:\n', '    if False:\n'),
    ('    if atual["pending_cadernos"]:\n', '    if True:\n'),
    ('ok.get(x["campo"]) == x["valor"] for x in fatos)', 'True for x in fatos)'),
    ('if msg["canal"] != "app":', 'if False:'),
    ('msg["fase"] != fase_calculada.get("fase")', 'False'),
    ('if msg["link"] != LINK_DA_FASE[msg["fase"]]:', 'if False:'),
    ('or len(valor) > maximo:', 'or False:'),
    ('if not escolha["hipotese"] and not sustenta:', 'if False:'),
    ('if escolha["hipotese"] and sustenta:', 'if False:'),
    ('if escolha["formato"] not in formatos_disponiveis:', 'if False:'),
    ('if o["origem"] not in ORIGENS_ACEITAS:', 'if False:'),
    ('suficiente = len(formatos) >= 2 and all(v == 0 for v in faltam.values())', 'suficiente = True'),
    ('if o["total"] == 0 or o["acertos"] > o["total"]:', 'if False:'),
    ('        if chave in chaves:', '        if False:'),
    ('d.get("aprovado_por") != "proprietario"', 'False'),
    ('            if valor in vistos:\n', '            if True:\n'),
    ('                if valor not in disponiveis:\n', '                if True:\n'),
    ('if rotulo.startswith("formato"):', 'if rotulo.startswith(""):'),
    ('if not isinstance(itens, list) or len(itens) > 50:', 'if not isinstance(itens, list):'),
    ('len(fatos) > limites["fatos_max"]', 'False'),
]
if subprocess.run(["git", "diff", "--quiet", "--", ALVO]).returncode != 0:
    sys.exit("BLOQUEADO: o alvo tem alteração não commitada; commite antes de mutar")
orig = open(ALVO, encoding="utf-8").read()
vivos = []
base = subprocess.run([sys.executable, "-m", "unittest", TESTE], capture_output=True, text=True, timeout=120)
if base.returncode != 0:
    sys.exit("BLOQUEADO: os testes não passam SEM mutação\n" + base.stderr[-400:])
try:
    for a, b in MUT:
        assert orig.count(a) == 1, a
        open(ALVO, "w", encoding="utf-8").write(orig.replace(a, b, 1))
        r = subprocess.run([sys.executable, "-m", "unittest", TESTE], capture_output=True, text=True, timeout=120)
        if r.returncode == 0:
            vivos.append(a)
finally:
    open(ALVO, "w", encoding="utf-8").write(orig)
print(f"{len(MUT)} mutantes, {len(MUT) - len(vivos)} mortos, {len(vivos)} vivos")
for v in vivos:
    print("VIVO:", v)
sys.exit(1 if vivos else 0)
