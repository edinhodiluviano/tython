from unittest.mock import patch

import pytest

import contas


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
