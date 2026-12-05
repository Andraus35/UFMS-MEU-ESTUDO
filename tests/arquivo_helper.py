"""Leitura de HANDOFF, PENDENCIAS e ROADMAP junto com o texto arquivado sem alteração (AUD-02, 05/12/2026).
Os testes de conteúdo histórico leem o conjunto: o arquivamento move o texto, não o apaga."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _corpo(p):
    s = p.read_text(encoding="utf-8")
    return s.split("\n\n", 2)[2] if s.startswith("# Arquivo de") else s


def com_arquivo(rel, *arquivos):
    texto = (ROOT / rel).read_text(encoding="utf-8")
    return texto + "\n" + "\n".join(_corpo(ROOT / "docs" / "arquivo" / a) for a in arquivos)


def handoff():
    return com_arquivo("memory/HANDOFF.md", "HANDOFF_ARQUIVO_20261205.md")


def pendencias():
    return com_arquivo("memory/PENDENCIAS_ABERTAS.md", "PENDENCIAS_ARQUIVO_20261205.md", "PENDENCIAS_ARQUIVO_20261205_B.md", "PENDENCIAS_ARQUIVO_20261205_C.md", "PENDENCIAS_ARQUIVO_20261205_D.md", "PENDENCIAS_ARQUIVO_20261205_E.md", "PENDENCIAS_ARQUIVO_20261205_F.md")


def roadmap():
    return com_arquivo("ROADMAP.md", "ROADMAP_ARQUIVO_20261205.md")


def ler(caminho):
    """Lê qualquer arquivo; HANDOFF, PENDENCIAS e ROADMAP vêm com o texto arquivado."""
    p = Path(caminho)
    rel = p.relative_to(ROOT).as_posix() if p.is_absolute() else p.as_posix()
    if rel == "memory/HANDOFF.md":
        return handoff()
    if rel == "memory/PENDENCIAS_ABERTAS.md":
        return pendencias()
    if rel == "ROADMAP.md":
        return roadmap()
    return (ROOT / rel).read_text(encoding="utf-8")
