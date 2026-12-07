"""Mutantes do filtro de desempenho do canal para nomes de assunto (lote TEC-FILTRO, 07/12/2026): cada mutante de scripts/canal_engenharia.py precisa ser MORTO por
tests.test_canal_engenharia. Uso manual (nao roda na CI): python scripts/mutar_canal_filtro_tec.py. Exige o alvo commitado; restaura sempre o original."""
import subprocess
import sys

ALVO = "scripts/canal_engenharia.py"
TESTE = "tests.test_canal_engenharia"
MUTANTES = [
    ('            folha = pedido["operacao"] == "tec_estrutura_caderno" and ROTULO_FOLHA', '            folha = ROTULO_FOLHA'),
    ('ROTULO_FOLHA.fullmatch(it["rotulo"].strip()) and VALOR_FOLHA.fullmatch(it["valor"].strip())', 'VALOR_FOLHA.fullmatch(it["valor"].strip())'),
    ('ROTULO_FOLHA.fullmatch(it["rotulo"].strip()) and VALOR_FOLHA.fullmatch(it["valor"].strip())', 'ROTULO_FOLHA.fullmatch(it["rotulo"].strip())'),
    ('(PROIBIDO_TEC_FOLHA if folha else PROIBIDO_TEC)', '(PROIBIDO_TEC_FOLHA if True else PROIBIDO_TEC)'),
    ('(PROIBIDO_TEC_FOLHA if folha else PROIBIDO_TEC)', '(PROIBIDO_TEC if folha else PROIBIDO_TEC)'),
    ('r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"', 'r"\\b(errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"'),
    ('r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"', 'r"\\b(acert\\w*|errou|percentual|minha resposta|meus?|minhas?)\\b|%"'),
    ('r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"', 'r"\\b(acert\\w*|errou|gabarito\\w*|minha resposta|meus?|minhas?)\\b|%"'),
    ('r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"', 'r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta)\\b|%"'),
    ('r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b|%"', 'r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|meus?|minhas?)\\b"'),
    ('r"^[^|%]+ > [^|%]+ \\| [0-9]{1,5}$"', 'r"^[^|]+ > [^|]+ \\| [0-9]{1,5}$"'),
    ('r"^[^|%]+ > [^|%]+ \\| [0-9]{1,5}$"', 'r"^[^|%]+ > [^|%]+ \\| [0-9]+$"'),
    ('r"^[^|%]+ > [^|%]+ \\| [0-9]{1,5}$"', 'r"^[^|%]+ > [^|%]+ \\| .+$"'),
    ('r"^[^|%]+ > [^|%]+ \\| [0-9]{1,5}$"', 'r"^[^|%]+ [^|%]+ \\| [0-9]{1,5}$"'),
    ('ROTULO_FOLHA = re.compile(r"^folha [0-9]{1,3}$", re.I)', 'ROTULO_FOLHA = re.compile(r"^.*$", re.I)'),
    ('PROIBIDO_TEC = re.compile(r"\\b(acert\\w*|errou|gabarito\\w*|desempenho|notas?|percentual|minha resposta|resultados?)\\b", re.I)', 'PROIBIDO_TEC = re.compile(r"\\b(acert\\w*|errou|gabarito\\w*|percentual|minha resposta|resultados?)\\b", re.I)'),
]
if subprocess.run(["git", "diff", "--quiet", "--", ALVO]).returncode != 0:
    sys.exit(f"BLOQUEADO: {ALVO} tem alteracao nao commitada; commite antes de mutar")
base = subprocess.run([sys.executable, "-m", "unittest", TESTE], capture_output=True, text=True, timeout=300)
if base.returncode != 0:
    sys.exit("BLOQUEADO: os testes nao passam SEM mutacao\n" + base.stderr[-400:])
orig = open(ALVO, encoding="utf-8").read()
vivos = []
try:
    for a, b in MUTANTES:
        assert orig.count(a) == 1, a
        open(ALVO, "w", encoding="utf-8").write(orig.replace(a, b, 1))
        r = subprocess.run([sys.executable, "-m", "unittest", TESTE], capture_output=True, text=True, timeout=300)
        if r.returncode == 0:
            vivos.append(b)
finally:
    open(ALVO, "w", encoding="utf-8").write(orig)
print(f"{len(MUTANTES)} mutantes, {len(MUTANTES) - len(vivos)} mortos, {len(vivos)} vivos")
for v in vivos:
    print("VIVO:", v[:120])
sys.exit(1 if vivos else 0)
