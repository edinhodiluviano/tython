import getpass
import sys

from tython.config import PASTA_PRIVADO
from tython.contas import criar_conta, ErroConta

print(f"A conta será criada em: {PASTA_PRIVADO / 'contas'}")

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
