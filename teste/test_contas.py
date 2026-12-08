from datetime import timedelta
from unittest.mock import patch

import pytest

import contas
from contas import ErroConta, SenhaIncorreta, UsuarioNaoEncontrado

SENHA_ANA = "senha-da-ana-1"


@pytest.fixture
def conta_ana(pasta_privado):
    return contas.criar_conta("ana", SENHA_ANA)


# ---------- Criar conta ----------

def test_criar_conta_grava_arquivo_sem_senha(pasta_privado):
    usuario = contas.criar_conta("Ana", SENHA_ANA)  # a maiúscula é normalizada

    assert usuario == "ana"
    arquivo = contas.PASTA_CONTAS / "ana.json"
    assert arquivo.exists()
    assert SENHA_ANA not in arquivo.read_text(encoding="utf-8")


@pytest.mark.parametrize("usuario, senha", [
    pytest.param("ana", "outra-senha-1", id="usuario-repetido"),
    pytest.param("bruno", "123", id="senha-curta"),
    pytest.param("../x", "senha-valida-1", id="usuario-malicioso"),
])
def test_criar_conta_recusa(conta_ana, usuario, senha):
    with pytest.raises(ErroConta):
        contas.criar_conta(usuario, senha)


# ---------- Login ----------

@pytest.mark.parametrize("usuario", ["ana", "ANA"])
def test_autenticar(conta_ana, usuario):
    assert contas.autenticar(usuario, SENHA_ANA) == "ana"


def test_autenticar_senha_errada(conta_ana):
    with pytest.raises(SenhaIncorreta):
        contas.autenticar("ana", "errada-errada")


def test_autenticar_usuario_inexistente(conta_ana):
    with pytest.raises(UsuarioNaoEncontrado):
        contas.autenticar("fantasma", SENHA_ANA)


# ---------- Sessões ----------

def test_sessao_valida(conta_ana):
    token = contas.criar_sessao("ana")
    assert contas.usuario_da_sessao(token) == "ana"


def test_sessao_token_falso(conta_ana):
    assert contas.usuario_da_sessao("token-falso") is None


def test_token_nao_fica_no_disco(conta_ana):
    token = contas.criar_sessao("ana")
    nomes = [p.stem for p in contas.PASTA_SESSOES.glob("*.json")]
    assert nomes  # a sessão foi gravada...
    assert token not in nomes  # ...mas não com o token como nome


def test_encerrar_sessao(conta_ana):
    token = contas.criar_sessao("ana")
    contas.encerrar_sessao(token)
    assert contas.usuario_da_sessao(token) is None


def test_sessao_expirada(conta_ana):
    with patch.object(contas, "SESSAO_DURACAO", timedelta(seconds=-1)):
        expirado = contas.criar_sessao("ana")
    assert contas.usuario_da_sessao(expirado) is None
