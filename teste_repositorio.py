from repositorio import (
    salvar_registro, ler_registro, listar_registros, ErroValidacao, mover_registro,
)

salvar_registro("conhecimentos", "openscad", {
    "nome": "OpenSCAD",
    "descricao": "Modelagem 3D usando código",
    "tags": ["3d", "impressao"],
    "criadoEm": "2026-12-06T10:00:00Z",
})

salvar_registro("aprender", "openscad", {
    "conhecimento": "openscad",
    "criadoEm": "2026-12-06T10:05:00Z",
}, usuario="ana")

print(ler_registro("aprender", "openscad", usuario="ana"))
print(list(listar_registros("conhecimentos")))

print("aprender:", list(listar_registros("aprender", usuario="ana")))
mover_registro("aprender", "ensinar", "openscad", usuario="ana")
print("aprender:", list(listar_registros("aprender", usuario="ana")))
print("ensinar:", list(listar_registros("ensinar", usuario="ana")))


# Estes dois DEVEM falhar:
try:
    salvar_registro("interesses", "openscad", {
        "conhecimento": "openscad",
        "papel": "observar",
        "criadoEm": "2026-12-06T10:05:00Z",
    }, usuario="ana")
except ErroValidacao as e:
    print("Erro esperado 1:", e)

try:
    salvar_registro("conhecimentos", "../../etc/passwd", {
        "nome": "x", "criadoEm": "2026-12-06T10:00:00Z",
    })
except ErroValidacao as e:
    print("Erro esperado 2:", e)
