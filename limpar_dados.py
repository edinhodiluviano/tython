import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).parent.resolve()
PASTA_DADOS = RAIZ / "dados"


def contar_arquivos(pasta):
    return sum(1 for p in pasta.rglob("*") if p.is_file())


def limpar_dados():
    """Apaga o conteúdo de dados/ SEM pedir confirmação.
    Devolve quantos arquivos foram apagados."""
    if not PASTA_DADOS.exists():
        return 0
    total = contar_arquivos(PASTA_DADOS)
    for item in PASTA_DADOS.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    return total


def main():
    if not PASTA_DADOS.exists():
        print("Não há pasta dados/, nada a fazer.")
        return

    total = contar_arquivos(PASTA_DADOS)
    print(f"Isto vai APAGAR {total} arquivo(s) em: {PASTA_DADOS}")
    print("Esta ação não tem volta (a menos que haja backup ou git).")

    if input('Para confirmar, digite exatamente "APAGAR": ') != "APAGAR":
        print("Cancelado. Nada foi apagado.")
        sys.exit(1)

    apagados = limpar_dados()
    print(f"Pronto. {apagados} arquivo(s) apagado(s).")


if __name__ == "__main__":
    main()
