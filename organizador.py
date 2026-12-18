"""Organizador de arquivos: separa os arquivos de uma pasta em subpastas por tipo.

Exemplo:
    python organizador.py ~/Downloads             # organiza de verdade
    python organizador.py ~/Downloads --simular   # só mostra o que faria
"""

from __future__ import annotations

import argparse
import csv
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path

CATEGORIAS: dict[str, set[str]] = {
    "Imagens": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic"},
    "Documentos": {".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".md"},
    "Planilhas": {".xls", ".xlsx", ".csv", ".ods"},
    "Apresentacoes": {".ppt", ".pptx", ".odp"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv"},
    "Audios": {".mp3", ".wav", ".ogg", ".m4a"},
    "Compactados": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Codigo": {".py", ".java", ".js", ".html", ".css", ".sql", ".json"},
    "Instaladores": {".exe", ".msi", ".dmg", ".deb"},
}
OUTROS = "Outros"


def categoria_do_arquivo(arquivo: Path) -> str:
    """Retorna o nome da categoria de acordo com a extensão do arquivo."""
    extensao = arquivo.suffix.lower()
    for categoria, extensoes in CATEGORIAS.items():
        if extensao in extensoes:
            return categoria
    return OUTROS


def destino_livre(destino: Path) -> Path:
    """Evita sobrescrever: se o nome já existe, acrescenta (1), (2)..."""
    if not destino.exists():
        return destino
    contador = 1
    while True:
        candidato = destino.with_name(f"{destino.stem} ({contador}){destino.suffix}")
        if not candidato.exists():
            return candidato
        contador += 1


def organizar(pasta: Path, simular: bool = False) -> list[dict[str, str]]:
    """Move cada arquivo da pasta para a subpasta da sua categoria.

    Retorna a lista de movimentações feitas (ou que seriam feitas, se simular=True).
    """
    if not pasta.is_dir():
        raise NotADirectoryError(f"Pasta não encontrada: {pasta}")

    movimentos: list[dict[str, str]] = []

    for arquivo in sorted(pasta.iterdir()):
        if not arquivo.is_file() or arquivo.name.startswith("."):
            continue
        if arquivo.name.startswith("relatorio_organizacao_"):
            continue  # não mexe nos relatórios gerados pelo próprio script

        categoria = categoria_do_arquivo(arquivo)
        pasta_destino = pasta / categoria
        destino = destino_livre(pasta_destino / arquivo.name)

        if not simular:
            pasta_destino.mkdir(exist_ok=True)
            shutil.move(str(arquivo), str(destino))

        movimentos.append(
            {"arquivo": arquivo.name, "categoria": categoria, "destino": str(destino.relative_to(pasta))}
        )

    return movimentos


def salvar_relatorio(pasta: Path, movimentos: list[dict[str, str]]) -> Path:
    """Grava um CSV com tudo o que foi movido, útil para conferir ou desfazer."""
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho = pasta / f"relatorio_organizacao_{carimbo}.csv"
    with caminho.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=["arquivo", "categoria", "destino"])
        escritor.writeheader()
        escritor.writerows(movimentos)
    return caminho


def main() -> None:
    parser = argparse.ArgumentParser(description="Organiza arquivos de uma pasta por tipo.")
    parser.add_argument("pasta", type=Path, help="pasta que será organizada")
    parser.add_argument("--simular", action="store_true", help="mostra o que seria feito sem mover nada")
    args = parser.parse_args()

    pasta = args.pasta.expanduser().resolve()
    movimentos = organizar(pasta, simular=args.simular)

    if not movimentos:
        print("Nenhum arquivo para organizar.")
        return

    for m in movimentos:
        print(f"{m['arquivo']:<40} -> {m['destino']}")

    resumo = Counter(m["categoria"] for m in movimentos)
    print("\nResumo:", ", ".join(f"{cat}: {qtd}" for cat, qtd in resumo.most_common()))

    if args.simular:
        print("\n(Simulação: nenhum arquivo foi movido.)")
    else:
        relatorio = salvar_relatorio(pasta, movimentos)
        print(f"\nRelatório salvo em: {relatorio.name}")


if __name__ == "__main__":
    main()
