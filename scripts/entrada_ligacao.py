"""Ligação do runner da caixa ao ponto de entrada dos gates (PEND-01): monta o `gate_entrada` que o `command_box_runner` aceita em `contexto`.

Biblioteca OFFLINE: tudo o que toca o mundo entra INJETADO (leitura de arquivo da caixa, horário confiável, Corretor e gateway). Sem a chave
`gate_entrada` no contexto o runner se comporta como antes; com ela, um comando que a caixa aceitaria só é promovido se o plano (arquivo irmão
`comandos/planos/<mesmo nome>`) existir, for válido, anteceder o comando e o comando passar por `gates_entrada.decidir`.

Convenções: o plano de um comando é `comandos/planos/<nome do comando>`; uma exceção da leitura ou do horário (erro transitório de API) PROPAGA, e o runner
mantém a entrada; plano ausente, horário indisponível ou plano inválido REJEITAM com um código (nunca o conteúdo).

O horário (`horario(caminho) -> ISO com fuso | None`) é a FONTE DA PROVA e precisa ser definida pelo servidor, não por quem propõe: a data de um commit git pode ser
antedatada por quem commita; vale a data de commit feita pela API do GitHub ou a primeira observação do próprio runner. Esta biblioteca não escolhe a fonte.

Limites: o efeito aqui é só AUTORIZAR (a escrita em `validados/` continua do runner); o gateway criado nesta biblioteca tem ledger em memória, por execução,
então a prova de repetição entre execuções é do ledger durável do runner (`comandos/ledger/`); o recibo do START provado é o do plano, não quem o emitiu.
"""
from __future__ import annotations

try:
    import command_box
    import delivery_gate
    import delivery_receipt_binding
    import gates_entrada
    import plano_declarado
except ModuleNotFoundError:  # pragma: no cover - uso como pacote
    from scripts import command_box, delivery_gate, delivery_receipt_binding, gates_entrada, plano_declarado

class _LedgerSemEstado:
    """A caixa já admitiu o nonce e a chave no ledger real ANTES do gate; a revalidação dentro do ponto de entrada é estática (como a da retomada do runner)."""

    def admit(self, nonce, chave, corpo):
        return "ok"


PLANOS = "comandos/planos/"
CAIXA = "comandos/"


def contexto_entrega_do_repositorio(root, sha_contrato):
    """Fábrica `papel -> contexto do delivery_gate`: edital do repositório e recibo esperado calculado no SHA do contrato. Sem projeção do aluno (o runner não a lê)."""
    edital = delivery_gate.carregar_edital(root)

    def por_papel(papel):
        return {"sha_contrato": sha_contrato, "edital": edital, "projecao": None, "recibo_esperado": delivery_receipt_binding.recibo_esperado(root, sha_contrato, papel)}
    return por_papel


def construir_gate(*, ler_arquivo, horario, corretor, contexto_entrega, state_revision, authorization_epoch=1, gateway=None):
    """Devolve `gate(nome, bruto, ctx) -> None | codigo`. `None` = pode promover."""
    autorizados = []
    gateway = gateway or corretor.gateway(sorted(set().union(*command_box.box_operations().values())))  # UM gateway por execução: a repetição dentro dela é detectada

    def marcador(parametros):  # o efeito autorizado aqui é só a decisão; quem escreve em `validados/` é o runner
        autorizados.append(True)
        return {"autorizado": True}

    def gate(nome, bruto, ctx):
        caminho_plano = PLANOS + nome
        bruto_plano = ler_arquivo(caminho_plano)  # exceção propaga: erro transitório mantém a entrada
        if bruto_plano is None:
            return "PLANO_AUSENTE"
        h_plano, h_comando = horario(caminho_plano), horario(CAIXA + nome)
        if h_plano is None or h_comando is None:
            return "HORARIO_INDISPONIVEL"
        try:
            plano = plano_declarado.ler_plano(bruto_plano, h_plano)
            plano_declarado.plano_antes_do_comando(h_plano, h_comando)
            leituras = plano_declarado.leituras_comprovadas(h_comando)
        except plano_declarado.PlanoInvalido as erro:
            return str(erro)
        proposta = {"run_id": plano["run_id"], "plano": plano, "start": plano["start"], "leituras_externas": leituras, "comando": {"nome": nome, "raw": bytes(bruto)}}
        try:
            origem = gates_entrada.ler_comando(proposta)["origin"]
        except ValueError:
            return "PROPOSTA_INVALIDA"
        entrega = contexto_entrega(origem) if callable(contexto_entrega) else contexto_entrega
        if not isinstance(entrega, dict):
            return "CONTEXTO_DE_ENTREGA_INDISPONIVEL"
        contexto = {"agora": ctx["agora"], "state_revision": state_revision, "authorization_epoch": authorization_epoch, "entrega": entrega, "caixa": dict(ctx, ledger=_LedgerSemEstado())}
        res = gates_entrada.decidir(proposta, contexto, corretor, marcador, gateway=gateway)
        if res["status"] == gates_entrada.EXECUTADO and res["efeito_externo"] and autorizados:
            return None
        return ":".join(x for x in (res["codigo"], res.get("verificador_codigo"), *(res.get("gateway_codigos") or ())) if x)

    return gate
