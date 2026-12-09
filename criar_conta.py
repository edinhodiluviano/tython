import getpass
import sys

from tython.config import DADOS_TESTE, PASTA_PRIVADO
from tython.contas import criar_conta, ErroConta

print(f"A conta será criada em: {PASTA_PRIVADO / 'contas'}")
if DADOS_TESTE:
    print("ATENÇÃO: modo de teste ativo. Essa pasta é PÚBLICA (vai para o GitHub).")
    if input("Continuar mesmo assim? (s/N): ").lower() != "s":
        sys.exit("Cancelado.")
        
usuario = input("Usuário: ")
senha = getpass.getpass("Senha: ")
if getpass.getpass("Repita a senha: ") != senha:
    print("As senhas não conferem.")
    sys.exit(1)

try:
    nome = criar_conta(usuario, senha)
except ErroConta as e:
    print(f"Erro: {e}")
    sys.exit(1)

print(f"Conta '{nome}' criada.")
