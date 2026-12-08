from pathlib import Path

RAIZ = Path(__file__).parent.resolve()

DADOS_TESTE = True

if DADOS_TESTE:  #Usar dados de teste
    PASTA_DADOS = RAIZ / "teste" / "dados" / "publico"
    PASTA_PRIVADO = RAIZ / "teste" / "dados" / "privado"
else:
    PASTA_DADOS = RAIZ / "dados" / "publico"
    PASTA_PRIVADO = RAIZ / "dados" / "privado"
