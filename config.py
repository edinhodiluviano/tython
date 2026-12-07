import os
from pathlib import Path

RAIZ = Path(__file__).parent.resolve()

DADOS_TESTE = True

if DADOS_TESTE:  #Usar dados de teste
    PASTA_DADOS = RAIZ / "teste" / "publico"
    PASTA_PRIVADO = RAIZ / "teste" / "privado"
else:
    PASTA_DADOS = RAIZ / "publico"
    PASTA_PRIVADO = RAIZ / "privado"
