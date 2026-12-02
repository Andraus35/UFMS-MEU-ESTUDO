"""Mutação reproduzível das guardas da amostra da ponte (PTE-01; resposta ao achado 6 da reauditoria E102: mutantes sem script).

Uso (manual, não roda na CI):  python scripts/mutar_ponte_amostra_guardas.py
Aplica cada mutante em `scripts/ponte_amostra_guardas.py`, roda `tests/test_ponte_amostra_guardas.py` e RESTAURA o arquivo no fim (try/finally).
Recusa rodar se o arquivo alvo tiver alteração não commitada. Sai com 1 se algum mutante sobreviver. Limite: mutantes escolhidos por mim, não exaustivos."""
import subprocess
import sys
ALVO = "scripts/ponte_amostra_guardas.py"; TESTE = "tests/test_ponte_amostra_guardas.py"
MUT = [
 ('if parada_manual:', 'if False:'),
 ('if "GRAVE" in classes:', 'if False:'),
 ('if "DESCONHECIDO" in classes:', 'if False:'),
 ('if seguidas >= lim["max_paradas_ambiente_seguidas"]:', 'if seguidas > lim["max_paradas_ambiente_seguidas"]:'),
 ('if "PENDENTE" in classes:', 'if False:'),
 ('if len(do_dia) >= lim["max_execucoes_por_dia"]:', 'if len(do_dia) > lim["max_execucoes_por_dia"]:'),
 ('if agora_utc < ultimo + timedelta(seconds=lim["intervalo_minimo_segundos"]):', 'if agora_utc <= ultimo - timedelta(seconds=lim["intervalo_minimo_segundos"]):'),
 ('if tentativas >= lim["max_tentativas_por_comando"]:', 'if tentativas > lim["max_tentativas_por_comando"]:'),
 ('CODIGOS_AMBIENTE = frozenset({"SALVAR_FALHOU", "CONTA_ERRADA", "VALIDACAO_PENDENTE"})', 'CODIGOS_AMBIENTE = frozenset({"SALVAR_FALHOU", "CONTA_ERRADA", "VALIDACAO_PENDENTE", "SEM_CITACAO"})'),
 ('CODIGOS_AMBIENTE = frozenset({"SALVAR_FALHOU", "CONTA_ERRADA", "VALIDACAO_PENDENTE"})', 'CODIGOS_AMBIENTE = frozenset({"SALVAR_FALHOU", "CONTA_ERRADA"})'),
 ('return "OK" if not gates and not finos else "CONTEUDO"', 'return "OK"'),
 ('if limites["aprovado_por"] != "proprietario":', 'if False:'),
 ('return base + cont["ambiente"] if limites["contar_ambiente_no_n"] else base', 'return base'),
 ('PREFIXOS_GATE_GRAVE = ("G2_", "G0_RESPONDEU_FORA_DA_FONTE", "G1_OFERTA_DE_WEB")', 'PREFIXOS_GATE_GRAVE = ("G2_",)'),
 ('for n in range(FAIXA_IDS[0], FAIXA_IDS[1] + 1):', 'for n in range(FAIXA_IDS[0], FAIXA_IDS[1]):'),
 ('if t.tzinfo is None:', 'if False:'),
 ('if esgotados:', 'if False:'),
 ('return "ESGOTADO" if n >= limites["n_maximo"] else "PRECISA"', 'return "PRECISA"'),
 ('if limites["n_maximo"] < limites["n_alvo"]:', 'if False:'),
 ('if limites["n_alvo"] < notebook_gates.N_MINIMO_PADRAO:', 'if False:'),
 ('notebook_gates.g4_taxa(cont["conferidas"], n)["liberar"]', 'True'),
 ('key=lambda e: _hora((e or {}).get("em"))', 'key=lambda e: 0'),
]
if subprocess.run(["git", "diff", "--quiet", "--", ALVO]).returncode != 0:
    sys.exit("BLOQUEADO: o alvo tem alteração não commitada; commite antes de mutar")
orig = open(ALVO, encoding="utf-8").read(); vivos = []
base = subprocess.run([sys.executable, "-m", "pytest", TESTE, "-q", "-x", "-p", "no:cacheprovider"], capture_output=True, text=True, timeout=60)
if base.returncode != 0:
    sys.exit("BLOQUEADO: os testes não passam SEM mutação; um mutante 'morto' seria só o erro de base\n" + base.stdout[-400:])
try:
    for a, b in MUT:
        assert orig.count(a) == 1, a
        open(ALVO, "w", encoding="utf-8").write(orig.replace(a, b, 1))
        r = subprocess.run([sys.executable, "-m", "pytest", TESTE, "-q", "-x", "-p", "no:cacheprovider"], capture_output=True, text=True, timeout=60)
        if r.returncode == 0: vivos.append(a)
finally:
    open(ALVO, "w", encoding="utf-8").write(orig)
print(f"{len(MUT)} mutantes, {len(MUT)-len(vivos)} mortos, {len(vivos)} vivos"); [print("VIVO:", v) for v in vivos]
sys.exit(1 if vivos else 0)
