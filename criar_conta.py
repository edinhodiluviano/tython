import getpass
import sys

from contas import criar_conta, ErroConta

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
