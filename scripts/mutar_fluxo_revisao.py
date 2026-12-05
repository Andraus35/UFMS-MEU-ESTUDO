"""Mutantes dos gates do fluxo estudo/revisão (B9B, E118) e das emendas do B9C (envelope RECOMENDACAO_REVISAO no delivery_gate; operação notebook_studio_gerar no canal):
cada mutante precisa ser MORTO pelo teste do seu alvo. Exige cada alvo commitado; restaura sempre o original."""
import subprocess
import sys

GRUPOS = [
    ("scripts/fluxo_revisao.py", "tests.test_fluxo_revisao", [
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
    ('if rotulo.startswith(ROTULOS_DE_FORMATO):', 'if rotulo.startswith(""):'),
    ('if not isinstance(itens, list) or len(itens) > 50:', 'if not isinstance(itens, list):'),
    ('len(fatos) > limites["fatos_max"]', 'False'),
    ('if rotulo.startswith(ROTULOS_DE_FORMATO):', 'if rotulo.startswith("formato"):'),
    ('valor = APELIDOS_DE_FORMATO.get(valor, valor)', 'valor = valor'),
    ('ROTULOS_DE_FORMATO = ("formato", "estudio")', 'ROTULOS_DE_FORMATO = ("formato", "estudio", "")'),
    ]),
    ("scripts/delivery_gate.py", "tests.test_delivery_gate", [
        ('fluxo["fase_calculada"].get("fase") != est["fase"]', 'False'),
        ('if est["link"] != fluxo_revisao.LINK_DA_FASE[est["fase"]]:', 'if False:'),
        ('        if "formato" in est:\n', '        if False:\n'),
        ('elif est.get("formato") not in formatos or not set(formatos) <= set(lim["formatos_vistos"]):', 'elif False:'),
        ('if est["topico"] not in validos:', 'if False:'),
        ('    if not fatos_ok:\n', '    if False:\n'),
        ('    elif not est["fatos"] and not est["hipotese"]:', '    elif False:'),
        ('or _QUESTAO.search(est["interpretacao"]) or _DISPONIB.search(est["interpretacao"]):', ':'),
        ('if fluxo_revisao._texto_livre(est["interpretacao"], lim["interpretacao_max"]) or', 'if False or'),
        ('set(est) in (CAMPOS_REVISAO, CAMPOS_REVISAO | {"formato"})', 'True'),
        ('    if not (lim and isinstance(fluxo, dict)', '    if False and not (lim and isinstance(fluxo, dict)'),
        ('    elif tipo == "RECOMENDACAO_REVISAO":', '    elif False:'),
        ('"RECOMENDACAO_REVISAO": "ORIENTACAO", ', ''),
        ('est["fase"] in fluxo_revisao.FASES and isinstance(est["hipotese"], bool)', 'True'),
    ]),
    ("scripts/canal_engenharia.py", "tests.test_canal_engenharia", [
        ('if formato.strip() != pedido["params"]["formato"]:', 'if False:'),
        ('if sorted(r for r in rotulos if r != "conta") != ["formato", "titulo"] or rotulos.count("conta") > 1:', 'if False:'),
        ('or rotulos.count("conta") > 1:', ':'),
        ('sorted(r for r in rotulos if r != "conta")', 'sorted(rotulos)'),
        ('    if not titulo.strip():', '    if False:'),
        ('if pedido["operacao"] == "notebook_studio_gerar" and resposta["estado"] == "RESPONDIDO":', 'if False:'),
        ('else re.compile(r"(?!)")', 'else re.compile(r".*")'),
        ('"formato": _formatos_do_estudio(),', '"formato": TITULO,'),
        ('"topico": _topicos(),', '"topico": TITULO,'),
        ('"lacuna": _lacunas()}', '"lacuna": TITULO}'),
        ('        return _lista_fechada([])\n\n\ndef _topicos', '        return re.compile(r".*")\n\n\ndef _topicos'),
    ]),
    ("scripts/canal_hook.py", "tests.test_canal_hook", [
        ('return pedido == refeito and ', 'return True and '),
        ('    if hook_id is None:\n', '    if False:\n'),
        ('if len(texto) > LIMITE_HOOK or (nome == "eng" and not texto.isascii()):', 'if False:'),
        ('    if resposta["estado"] == "PARADO":\n        return True, None', '    if False:\n        return True, None'),
        ('        if it["rotulo"] in relatado:', '        if False:'),
        ('    if set(relatado) != set(esperado):', '    if False:'),
        ('        if relatado[k] != v:', '        if False:'),
        ('"TEXTO_DIVERGENTE" if k in ("caracteres", "inicio", "fim") else "CONTROLE_FALHOU"', '"TEXTO_DIVERGENTE"'),
        ('        if frase not in t:', '        if False:'),
        ('    if not validar_pedido(pedido, config, repo):\n        return False, "PEDIDO_INVALIDO"', '    if False:\n        return False, "PEDIDO_INVALIDO"'),
        ('    if len(set(i for i in ids.values() if i)) != len([i for i in ids.values() if i]):', '    if False:'),
    ]),
    ("scripts/hook_via.py", "tests.test_canal_hook", [
        ('if arq_texto.read_text(encoding="utf-8") != texto:', 'if False:'),
        ('    if (base / "PARAR").exists():', '    if False:'),
        ('if ops.esperar_resposta(id_) is None:', 'if False:'),
        ('    if n > 8999:', '    if False:'),
    ]),
]
total, vivos = 0, []
for alvo, _, _ in GRUPOS:
    if subprocess.run(["git", "diff", "--quiet", "--", alvo]).returncode != 0:
        sys.exit(f"BLOQUEADO: {alvo} tem alteração não commitada; commite antes de mutar")
for alvo, teste, muts in GRUPOS:
    base = subprocess.run([sys.executable, "-m", "unittest", teste], capture_output=True, text=True, timeout=300)
    if base.returncode != 0:
        sys.exit(f"BLOQUEADO: os testes de {alvo} não passam SEM mutação\n" + base.stderr[-400:])
    orig = open(alvo, encoding="utf-8").read()
    try:
        for a, b in muts:
            assert orig.count(a) == 1, (alvo, a)
            open(alvo, "w", encoding="utf-8").write(orig.replace(a, b, 1))
            r = subprocess.run([sys.executable, "-m", "unittest", teste], capture_output=True, text=True, timeout=300)
            total += 1
            if r.returncode == 0:
                vivos.append(f"{alvo}: {a}")
    finally:
        open(alvo, "w", encoding="utf-8").write(orig)
print(f"{total} mutantes, {total - len(vivos)} mortos, {len(vivos)} vivos")
for v in vivos:
    print("VIVO:", v)
sys.exit(1 if vivos else 0)
