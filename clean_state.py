#!/usr/bin/env python3
"""Script para limpar monitor_state.json removendo itens irrelevantes.

Remove itens que correspondem a termos excluídos (provas, notas oficiais,
desistências, portarias, editais de cumprimento, etc.) que não são
editais de abertura de inscrições.
"""

import json
import re
from pathlib import Path

STATE_PATH = Path(__file__).parent / "monitor_state.json"

# Termos que indicam atos posteriores, não abertura de inscrições
TERMOS_EXCLUIDOS = re.compile(
    r"\b(retifica\w*|resultad\w*|gabarit\w*|convoca\w*|nomea\w*|"
    r"homologa\w*|classifica\w*|impugna\w*|reembols\w*|suspens\w*|"
    r"pedido de isen[cç]\w*|lista de aprovados|respostas? aos recursos|"
    r"recurso contra o resultado|desist[eê]nci\w*|reintegra\w*|"
    r"(?:sub[\s_-]+)?judice|edital de cumprimento|nota oficial|"
    r"cadernos? de provas?|provas?(?:[\s_-]+de)?[\s_-]+(?:acesso[\s_-]+direto|pr[eé][\s_-]+requisito)|"
    r"portaria (?:de )?comiss[aã]o organizadora|comiss[aã]o organizadora do edital|"
    r"pedido de final de fila|est[aá]gio|visualizar|^portaria\b)\b",
    re.I,
)

# Nomes de arquivos frequentemente usam underscores
def tem_termo_excluido(texto: str) -> bool:
    """Verifica se o texto contém termos que indicam atos não-relevantes."""
    normalizado = texto.replace("_", " ").replace("-", " ")
    if TERMOS_EXCLUIDOS.search(normalizado):
        return True
    # Cadernos de questões ou arquivos intitulados PROVA não são editais
    return bool(re.match(r"^(?:\d+\s*[-.]?\s*)?(?:provas?|caderno)\b", normalizado, re.I))


def limpar_estado():
    """Remove itens irrelevantes do monitor_state.json."""
    if not STATE_PATH.exists():
        print(f"Arquivo não encontrado: {STATE_PATH}")
        return

    with STATE_PATH.open("r", encoding="utf-8") as f:
        estado = json.load(f)

    itens_originais = estado.get("items", {})
    print(f"Itens no estado original: {len(itens_originais)}")

    itens_limpos = {}
    removidos = []

    for chave, item in itens_originais.items():
        titulo = item.get("title", "")
        if tem_termo_excluido(titulo):
            removidos.append((chave[:16] + "...", titulo))
        else:
            itens_limpos[chave] = item

    print(f"Itens após limpeza: {len(itens_limpos)}")
    print(f"Itens removidos: {len(removidos)}")

    if removidos:
        print("\nItens removidos:")
        for chave_curta, titulo in removidos:
            print(f"  - {chave_curta}: {titulo[:80]}")

    # Backup
    backup_path = STATE_PATH.with_suffix(".json.backup")
    backup_path.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nBackup salvo em: {backup_path}")

    # Salvar estado limpo
    estado_limpo = {
        "updated_at": estado.get("updated_at"),
        "items": itens_limpos,
    }
    STATE_PATH.write_text(json.dumps(estado_limpo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Estado limpo salvo em: {STATE_PATH}")


if __name__ == "__main__":
    limpar_estado()