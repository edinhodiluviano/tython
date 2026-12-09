from unittest.mock import patch

import pytest

import contas
import limpar_dados
import repositorio


@pytest.fixture
def pasta_privado(tmp_path):
    """Faz o módulo contas gravar contas e sessões numa pasta temporária,
    sem tocar em teste/dados/privado/.

    É preciso trocar os valores dentro do próprio módulo contas: ele copiou
    os caminhos de config.py quando foi importado."""
    with (
        patch.object(contas, "PASTA_CONTAS", tmp_path / "contas"),
        patch.object(contas, "PASTA_SESSOES", tmp_path / "sessoes"),
    ):
        yield tmp_path


@pytest.fixture
def pasta_dados(tmp_path):
    """Faz repositorio e limpar_dados usarem uma pasta temporária,
    sem tocar em teste/dados/publico/."""
    pasta = tmp_path / "publico"
    with (
        patch.object(repositorio, "PASTA_DADOS", pasta),
        patch.object(limpar_dados, "PASTA_DADOS", pasta),
    ):
        yield pasta
