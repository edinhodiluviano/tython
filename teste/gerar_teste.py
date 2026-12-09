import shutil

import sys
from pathlib import Path

# Deixa o Python enxergar o pacote tython e os scripts da raiz do projeto
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tython.config import DADOS_TESTE, PASTA_PRIVADO, RAIZ
from tython.contas import criar_conta
from limpar_dados import limpar_dados
from tython.repositorio import salvar_registro

# Trava de segurança: nunca apagar o privado/ verdadeiro.
assert (RAIZ / "teste") in PASTA_PRIVADO.parents
DATA = "2026-01-01T00:00:00Z"

CONHECIMENTOS = {
    "openscad": ("OpenSCAD", "Modelagem 3D usando código", ["3d", "impressao","programacao"]),
    "soldagem": ("Soldagem", "Solda de componentes eletrônicos", ["eletronica"]),
    "eletronica-basica": ("Eletrônica Básica", "Primeiros passos com circuitos", ["eletronica"]),
    "python": ("Python", "Programação com Python", ["programacao"]),
}

USUARIOS = {
    "ana":   {"senha": "demo-ana-123",   "mestre": None,  "pode_convidar": True,
              "aprender": ["eletronica-basica"], "ensinar": ["openscad", "python"]},
    "bruno": {"senha": "demo-bruno-123", "mestre": "ana", "pode_convidar": False,
              "aprender": ["openscad", "soldagem"], "ensinar": ["eletronica-basica"]},
    "carla": {"senha": "demo-carla-123", "mestre": "ana", "pode_convidar": False,
              "aprender": ["python"], "ensinar": ["soldagem"]},
}
print("Recriando os dados de teste...")
limpar_dados()
shutil.rmtree(PASTA_PRIVADO, ignore_errors=True)

for chave, (nome, descricao, tags) in CONHECIMENTOS.items():
    salvar_registro("conhecimentos", chave, {
        "nome": nome, "descricao": descricao, "tags": tags, "criadoEm": DATA,
    })

for usuario, info in USUARIOS.items():
    criar_conta(usuario, info["senha"],
                mestre=info["mestre"], pode_convidar=info["pode_convidar"])
    for colecao in ("aprender", "ensinar"):
        for chave in info[colecao]:
            salvar_registro(colecao, chave, {
                "conhecimento": chave, "criadoEm": DATA,
            }, usuario=usuario)

print("\nPronto. Contas de DEMONSTRAÇÃO (senhas públicas):")
for usuario, info in USUARIOS.items():
    print(f"  {usuario} / {info['senha']}")
