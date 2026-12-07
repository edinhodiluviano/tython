from datetime import datetime, timezone

import sys
from pathlib import Path

# Deixa o Python enxergar os módulos da raiz do projeto (repositorio, contas, config...)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from limpar_dados import limpar_dados
from repositorio import (
    salvar_registro, ler_registro, listar_registros,
    ErroValidacao, RegistroNaoEncontrado,
)

DATA_PADRAO = "2026-01-01T00:00:00Z"


def agora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def deve_falhar(excecao, descricao, funcao):
    try:
        funcao()
    except excecao as e:
        print(f"   ok, erro esperado ({descricao}): {e}")
    else:
        raise AssertionError(f"deveria ter falhado: {descricao}")


print("ATENÇÃO: este teste APAGA tudo em dados/ antes de começar.\n")

# 1. Limpeza
apagados = limpar_dados()
print(f"1. limpar_dados: {apagados} arquivo(s) apagado(s)")
assert listar_registros("conhecimentos") == {}
assert listar_registros("aprender", usuario="ana") == {}
assert listar_registros("ensinar", usuario="ana") == {}

# 2. Um conhecimento
salvar_registro("conhecimentos", "openscad", {
    "nome": "OpenSCAD",
    "descricao": "Modelagem 3D usando código",
    "tags": ["3d", "impressao"],
    "criadoEm": DATA_PADRAO,
})
assert "openscad" in listar_registros("conhecimentos")
print("2. conhecimento 'openscad' criado")

# 3. Interesse em aprender, com data padrão
salvar_registro("aprender", "openscad", {
    "conhecimento": "openscad",
    "criadoEm": DATA_PADRAO,
}, usuario="ana")
registro = ler_registro("aprender", "openscad", usuario="ana")
assert registro["criadoEm"] == DATA_PADRAO
print(f"3. aprender/openscad criado com data padrão: {registro['criadoEm']}")

# 4. Interesse em ensinar, com a data atual (mesma pessoa, mesmo conhecimento)
data_atual = agora()
salvar_registro("ensinar", "openscad", {
    "conhecimento": "openscad",
    "criadoEm": data_atual,
}, usuario="ana")
registro = ler_registro("ensinar", "openscad", usuario="ana")
assert registro["criadoEm"] == data_atual
assert data_atual != DATA_PADRAO
print(f"4. ensinar/openscad criado com data atual: {registro['criadoEm']}")

# 5. Os dois coexistem (duplicado de propósito)
assert "openscad" in listar_registros("aprender", usuario="ana")
assert "openscad" in listar_registros("ensinar", usuario="ana")
print("5. 'openscad' existe em aprender e em ensinar")

# 6. Coisas que DEVEM ser recusadas
print("6. validações:")
deve_falhar(ErroValidacao, "falta criadoEm", lambda: salvar_registro(
    "conhecimentos", "teste", {"nome": "Sem data"}))
deve_falhar(ErroValidacao, "chave maliciosa", lambda: salvar_registro(
    "conhecimentos", "../../etc/passwd", {"nome": "x", "criadoEm": DATA_PADRAO}))
deve_falhar(ErroValidacao, "coleção que não existe", lambda: salvar_registro(
    "interesses", "openscad", {"conhecimento": "openscad", "criadoEm": DATA_PADRAO},
    usuario="ana"))
deve_falhar(RegistroNaoEncontrado, "registro inexistente", lambda: ler_registro(
    "conhecimentos", "nao-existe"))

print("\nTodos os testes passaram.")
