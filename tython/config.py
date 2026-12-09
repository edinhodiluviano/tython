from pathlib import Path

# Raiz do projeto (a pasta acima de tython/).
RAIZ = Path(__file__).resolve().parent.parent

DADOS_TESTE = True

if DADOS_TESTE:  #Usar dados de teste
    PASTA_DADOS = RAIZ / "teste" / "dados" / "publico"
    PASTA_PRIVADO = RAIZ / "teste" / "dados" / "privado"
else:
    PASTA_DADOS = RAIZ / "dados" / "publico"
    PASTA_PRIVADO = RAIZ / "dados" / "privado"
