# Organizador de Arquivos em Python

Script de linha de comando que organiza uma pasta bagunçada (como a de Downloads), separando os arquivos em subpastas por tipo: Imagens, Documentos, Planilhas, Vídeos, Código etc. Projeto de estudo para praticar automação com Python.

## Funcionalidades

- Classifica arquivos pela extensão em 9 categorias (o resto vai para `Outros`)
- **Modo simulação** (`--simular`): mostra o que seria feito sem mover nada
- **Não sobrescreve** arquivos: se já existir um com o mesmo nome, cria `foto (1).png`
- Ignora arquivos ocultos e subpastas
- Gera um **relatório CSV** com tudo o que foi movido
- Testes automatizados com pytest

## Como usar

Precisa de Python 3.9+. Não usa bibliotecas externas.

```bash
python organizador.py ~/Downloads --simular   # testa primeiro
python organizador.py ~/Downloads             # organiza de verdade
```

Exemplo de saída:

```
contrato.pdf                             -> Documentos/contrato.pdf
foto.png                                 -> Imagens/foto.png
vendas.xlsx                              -> Planilhas/vendas.xlsx

Resumo: Documentos: 1, Imagens: 1, Planilhas: 1
Relatório salvo em: relatorio_organizacao_20261218_130000.csv
```

## Testes

```bash
pip install pytest
pytest
```

## Tecnologias

Python 3 (pathlib, shutil, argparse, csv), pytest.
