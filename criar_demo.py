from contas import criar_conta, ErroConta

CONTAS_DEMO = {
    "ana": "demo-ana-123",
    "bruno": "demo-bruno-123",
}

print("ATENÇÃO: contas de DEMONSTRAÇÃO, com senhas públicas.")
print("Nunca use num servidor com pessoas reais.\n")

for usuario, senha in CONTAS_DEMO.items():
    try:
        criar_conta(usuario, senha)
        print(f"criada: {usuario} (senha: {senha})")
    except ErroConta:
        print(f"já existe: {usuario}")
