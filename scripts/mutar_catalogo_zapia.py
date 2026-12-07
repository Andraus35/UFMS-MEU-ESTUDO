"""Mutantes do catalogo da Zapia (E132): cada mutante de scripts/catalogo_zapia.py precisa ser MORTO por tests.test_catalogo_zapia. Uso manual (nao roda na CI):
python scripts/mutar_catalogo_zapia.py. Exige o alvo commitado; restaura sempre o original."""
import subprocess
import sys

ALVO = "scripts/catalogo_zapia.py"
TESTE = "tests.test_catalogo_zapia"
MUTANTES = [
    ('    if not isinstance(texto, str) or not texto.strip():', '    if False:'),
    ('    if not NOME.fullmatch(nome):\n        p.append("nome de operacao fora do padrao")', '    if False:\n        p.append("nome de operacao fora do padrao")'),
    ('    if not texto.isascii():\n        p.append("nao ASCII")', '    if False:\n        p.append("nao ASCII")'),
    ('    if len(texto) > LIMITE_PROCEDIMENTO:', '    if False:'),
    ('    if "\\r" in texto or "\\x00" in texto:', '    if False:'),
    ('    if not m or m.group(1) != nome:\n        p.append("1a linha', '    if not m:\n        p.append("1a linha'),
    ('    elif primeira != etiqueta_de(nome, texto):', '    elif False:'),
    ('        if not u.startswith(HOSTS_PERMITIDOS):', '        if False:'),
    ('    if PROIBIDO.search(corpo):', '    if False:'),
    ('    if ce.scan_proibido(corpo) or ce.tem_telefone(corpo):', '    if ce.scan_proibido(corpo):'),
    ('    if params_da_operacao is None:\n        p.append', '    if False:\n        p.append'),
    ('        if not usados <= set(params_da_operacao):', '        if False:'),
    ('        if set(params_da_operacao) - usados:', '        if False:'),
    ('    if sorted(lista) != nomes:', '    if False:'),
    ('        if not tem_teste(n, raiz):', '        if False:'),
    ('    return t.is_file() and f\'"{nome}"\' in t.read_text(encoding="utf-8")', '    return True'),
    ('    if nome not in LISTA_FIXA:\n        raise ValueError("operacao fora da lista fixa")', '    if False:\n        raise ValueError("operacao fora da lista fixa")'),
    ('    if not m or m.group(1) != nome:\n        raise ValueError("arquivo sem etiqueta valida")', '    if not m:\n        raise ValueError("arquivo sem etiqueta valida")'),
    ('    return eco in (esperado, f"CATALOGO {nome} {esperado}")', '    return True'),
    ('    if not isinstance(eco, str):\n        return False', '    if False:\n        return False'),
    ('    if not re.fullmatch(r"[A-Z0-9]{3,6}", marcador) or not lista or any(not NOME.fullmatch(n) for n in lista) or not REF.fullmatch(ref):', '    if False:'),
    ('    )\n    if len(t) > LIMITE_HOOK or not t.isascii():', '    )\n    if False:'),
    ('copied letter for letter")\n    if len(t) > LIMITE_HOOK or not t.isascii():', 'copied letter for letter")\n    if False:'),
    ('LISTA_FIXA = ("notebook_listar", "tec_listar_cadernos", "tec_estrutura_caderno")', 'LISTA_FIXA = ("notebook_listar", "tec_listar_cadernos", "tec_estrutura_caderno", "notebook_renomear")'),
    ('        f"Step 0: GET {b}/PARAR', '        f"Step 0x: GET {b}/PARAR'),
    ('as the Authorization header for api.github.com only', 'as the Authorization header'),
    ('f"Proceed only if origem is exactly orquestrador and operacao is exactly one of: {\', \'.join(lista)}.', 'f"Proceed only if operacao is exactly one of: {\', \'.join(lista)}.'),
    ("the FIRST item has rotulo 'catalogo'", "the first item may be anything"),
    ('def corpo_da(texto: str) -> str:\n    return texto.split("\\n", 1)[1] if "\\n" in texto else ""', 'def corpo_da(texto: str) -> str:\n    return texto'),
    ('hashlib.sha256(corpo_da(texto).encode(\'utf-8\')).hexdigest()[:16]', 'hashlib.sha256(corpo_da(texto).encode(\'utf-8\')).hexdigest()[:15]'),
    ('r"\\b(delete\\w*|', 'r"\\b(deleteX\\w*|'),
    ('r"send\\w*|', 'r"sendX\\w*|'),
    ('|body|corpo|', '|bodyX|corpo|'),
    ('|passwords?|', '|passwordsX?|'),
    ('|hooks?|routines?|reminders?|', '|hooksX?|routines?|reminders?|'),
    ('NOVO e RECORRENTE (não de uso único) na conta', 'NOVO na conta'),
    ('Não altere nenhum outro hook (o ENG, o N1X, o HOOK', 'Pode alterar (o ENG, o N1X, o HOOK'),
    ('estão), não crie rotina nem lembrete e não execute', 'estão), e não execute'),
    ('f"Se o texto passar de 4000 caracteres na sua ferramenta, diga o tamanho e NÃO salve. Depois de salvar, mostre', 'f"Depois de salvar, mostre'),
    ('+ "\\n") if k == 3 else', '+ "\\n") if k == 4 else'),
    (' or not REF.fullmatch(ref):\n        raise', ':\n        raise'),
    ('REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,60}$")', 'REF = re.compile(r".*")'),
    ('REF_PADRAO = "main"', 'REF_PADRAO = "dev"'),
    ('    if operacao not in LISTA_FIXA or not arq.is_file():', '    if False:'),
    ('    if problemas(operacao, proc):\n        raise ValueError("procedimento recusado', '    if False:\n        raise ValueError("procedimento recusado'),
    ("{' '.join(corpo.split())} ", "{' '.join(corpo.split()[:3])} "),
    ('    i, j = base.index("Step 3: GET "), base.index("Step 4: ")', '    i, j = base.index("Step 3: GET "), base.index("Step 5")'),
    ('Label: {rotulo} .', 'Label: x .'),
    ('t = base[:i] + passo3 + base[j:]', 't = base'),
    ('t = t.replace("the label line copied in step 3", "the Label text of step 3 copied letter for letter")', 't = t'),
    ('= "Step 3: do ONLY this fixed procedure" if fixo else', '= "CATALOGO_AUSENTE" if fixo else'),
    ('texto = hook_fixo(fixo, repo, marcador) if fixo else', 'texto = hook_fixo(fixo, repo, marcador) if False else'),
    ('<id> = eng- plus the 4 digits (e.g. eng-0033), never the digits alone. If not,', 'If not,'),
    ('        if not re.fullmatch(r"[0-9a-f]{8}", atualizar):', '        if False:'),
    ('    if atualizar is not None:', '    if False:'),
    ('NÃO crie hook, NÃO apague hook e NÃO altere nenhum outro hook', 'Pode criar hook'),
    ('ATUALIZE o hook de Gmail EXISTENTE com id {atualizar}', 'CRIE UM hook com id {atualizar}'),
    ('eco = eco.strip().rstrip(" .")', 'eco = eco.strip()'),
    ('    return eco in (esperado, f"CATALOGO {nome} {esperado}")', '    return eco.endswith(esperado[:8])'),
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
            vivos.append(a)
finally:
    open(ALVO, "w", encoding="utf-8").write(orig)
print(f"{len(MUTANTES)} mutantes, {len(MUTANTES) - len(vivos)} mortos, {len(vivos)} vivos")
for v in vivos:
    print("VIVO:", v)
sys.exit(1 if vivos else 0)
