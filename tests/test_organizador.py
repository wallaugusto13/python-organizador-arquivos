import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from organizador import categoria_do_arquivo, organizar, salvar_relatorio  # noqa: E402


def criar(pasta: Path, *nomes: str) -> None:
    for nome in nomes:
        (pasta / nome).write_text("conteudo")


def test_categoria_por_extensao():
    assert categoria_do_arquivo(Path("foto.JPG")) == "Imagens"
    assert categoria_do_arquivo(Path("notas.xlsx")) == "Planilhas"
    assert categoria_do_arquivo(Path("main.java")) == "Codigo"
    assert categoria_do_arquivo(Path("arquivo.xyz")) == "Outros"


def test_organizar_move_para_subpastas(tmp_path):
    criar(tmp_path, "foto.png", "contrato.pdf", "dados.csv", "misterio.xyz")
    movimentos = organizar(tmp_path)

    assert len(movimentos) == 4
    assert (tmp_path / "Imagens" / "foto.png").exists()
    assert (tmp_path / "Documentos" / "contrato.pdf").exists()
    assert (tmp_path / "Planilhas" / "dados.csv").exists()
    assert (tmp_path / "Outros" / "misterio.xyz").exists()


def test_simular_nao_move_nada(tmp_path):
    criar(tmp_path, "foto.png")
    movimentos = organizar(tmp_path, simular=True)

    assert movimentos[0]["categoria"] == "Imagens"
    assert (tmp_path / "foto.png").exists()
    assert not (tmp_path / "Imagens").exists()


def test_nao_sobrescreve_arquivo_existente(tmp_path):
    (tmp_path / "Imagens").mkdir()
    (tmp_path / "Imagens" / "foto.png").write_text("antiga")
    criar(tmp_path, "foto.png")

    organizar(tmp_path)

    assert (tmp_path / "Imagens" / "foto.png").read_text() == "antiga"
    assert (tmp_path / "Imagens" / "foto (1).png").exists()


def test_ignora_ocultos_e_pastas(tmp_path):
    criar(tmp_path, ".oculto", "foto.png")
    (tmp_path / "subpasta").mkdir()

    movimentos = organizar(tmp_path)

    assert [m["arquivo"] for m in movimentos] == ["foto.png"]
    assert (tmp_path / ".oculto").exists()


def test_relatorio_csv(tmp_path):
    criar(tmp_path, "foto.png")
    movimentos = organizar(tmp_path)
    relatorio = salvar_relatorio(tmp_path, movimentos)

    linhas = relatorio.read_text(encoding="utf-8").splitlines()
    assert linhas[0] == "arquivo,categoria,destino"
    assert linhas[1].startswith("foto.png,Imagens,")
