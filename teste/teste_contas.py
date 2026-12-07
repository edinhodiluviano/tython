import tempfile
from datetime import timedelta
from pathlib import Path

import sys
from pathlib import Path

# Deixa o Python enxergar os módulos da raiz do projeto (repositorio, contas, config...)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import contas
from contas import ErroConta, UsuarioNaoEncontrado, SenhaIncorreta

def deve_falhar(excecao, descricao, funcao):
    try:
        funcao()
    except excecao as e:
        print(f"   ok, erro esperado ({descricao}): {type(e).__name__}")
    else:
        raise AssertionError(f"deveria ter falhado: {descricao}")


with tempfile.TemporaryDirectory() as tmp:
    contas.PASTA_CONTAS = Path(tmp) / "contas"
    contas.PASTA_SESSOES = Path(tmp) / "sessoes"

    print("1. criar conta")
    contas.criar_conta("Ana", "senha-da-ana-1")  # a maiúscula é normalizada
    arquivo = contas.PASTA_CONTAS / "ana.json"
    assert arquivo.exists()
    assert "senha-da-ana-1" not in arquivo.read_text(encoding="utf-8")
    print("   ok: ana.json criado, sem a senha em texto puro")

    print("2. recusas ao criar")
    deve_falhar(ErroConta, "usuário repetido", lambda: contas.criar_conta("ana", "outra-senha-1"))
    deve_falhar(ErroConta, "senha curta", lambda: contas.criar_conta("bruno", "123"))
    deve_falhar(ErroConta, "usuário malicioso", lambda: contas.criar_conta("../x", "senha-valida-1"))

    print("3. login")
    assert contas.autenticar("ana", "senha-da-ana-1") == "ana"
    assert contas.autenticar("ANA", "senha-da-ana-1") == "ana"
    print("   ok: login funciona, inclusive com maiúsculas")
    deve_falhar(SenhaIncorreta, "senha errada", lambda: contas.autenticar("ana", "errada-errada"))
    deve_falhar(UsuarioNaoEncontrado, "usuário que não existe", lambda: contas.autenticar("fantasma", "senha-da-ana-1"))

    print("4. sessões")
    token = contas.criar_sessao("ana")
    assert contas.usuario_da_sessao(token) == "ana"
    assert contas.usuario_da_sessao("token-falso") is None
    nomes = [p.stem for p in contas.PASTA_SESSOES.glob("*.json")]
    assert token not in nomes
    print("   ok: sessão válida, e o token não aparece no disco")

    contas.encerrar_sessao(token)
    assert contas.usuario_da_sessao(token) is None
    print("   ok: depois de sair, o token deixa de valer")

    duracao = contas.SESSAO_DURACAO
    contas.SESSAO_DURACAO = timedelta(seconds=-1)
    expirado = contas.criar_sessao("ana")
    contas.SESSAO_DURACAO = duracao
    assert contas.usuario_da_sessao(expirado) is None
    print("   ok: sessão expirada é recusada")

print("\nTodos os testes passaram.")
