import re
import unicodedata
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from pydantic import BaseModel


from tython import ui
from tython import contas
from tython.contas import ErroConta, ErroLogin, SemPermissao, UsuarioJaExiste
from tython.repositorio import (
    salvar_registro, ler_registro, listar_registros, usuarios_com_registro,
    ErroValidacao, RegistroNaoEncontrado,
)

app = FastAPI(title="Tython")
app.include_router(ui.router)

COOKIE_SESSAO = "tython_sessao"


def agora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gerar_chave(texto):
    """'Eletrônica Básica' -> 'eletronica-basica'"""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    chave = re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")
    return chave[:64].strip("-")


def exigir_conhecimento(chave):
    try:
        return ler_registro("conhecimentos", chave)
    except RegistroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Conhecimento não encontrado")
    except ErroValidacao as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------- Login e convites ----------

class Login(BaseModel):
    usuario: str
    senha: str


class NovoConvite(BaseModel):
    usuario: str


class TrocaDeSenha(BaseModel):
    senha_atual: str
    senha_nova: str


def usuario_logado(request: Request):
    """Dependência: devolve quem está logado ou recusa o pedido (401)."""
    usuario = contas.usuario_da_sessao(request.cookies.get(COOKIE_SESSAO))
    if usuario is None:
        raise HTTPException(status_code=401, detail="Você precisa estar logado")
    return usuario


def usuario_ativo(usuario: str = Depends(usuario_logado)):
    """Como usuario_logado, mas também exige que a senha provisória já tenha sido trocada."""
    if contas.ler_conta(usuario)["precisaTrocarSenha"]:
        raise HTTPException(
            status_code=403,
            detail="Troque a senha provisória em POST /trocar-senha antes de continuar",
        )
    return usuario


@app.post("/login")
def login(dados: Login, response: Response):
    try:
        usuario = contas.autenticar(dados.usuario, dados.senha)
    except ErroLogin as e:
        raise HTTPException(status_code=401, detail=str(e))

    token = contas.criar_sessao(usuario)
    response.set_cookie(
        key=COOKIE_SESSAO,
        value=token,
        max_age=int(contas.SESSAO_DURACAO.total_seconds()),
        httponly=True,    # o JavaScript da página não consegue ler este cookie
        samesite="lax",   # não é enviado em pedidos disparados por outros sites
    )
    return {
        "usuario": usuario,
        "precisaTrocarSenha": contas.ler_conta(usuario)["precisaTrocarSenha"],
    }


@app.post("/logout")
def logout(request: Request, response: Response):
    contas.encerrar_sessao(request.cookies.get(COOKIE_SESSAO))
    response.delete_cookie(COOKIE_SESSAO)
    return {"mensagem": "Sessão encerrada"}


@app.get("/eu")
def quem_sou_eu(usuario: str = Depends(usuario_logado)):
    conta = contas.ler_conta(usuario)
    return {
        "usuario": usuario,
        "mestre": conta["mestre"],
        "mestres": conta["mestres"],
        "podeConvidar": conta["podeConvidar"],
        "precisaTrocarSenha": conta["precisaTrocarSenha"],
    }


@app.post("/trocar-senha")
def trocar_senha(dados: TrocaDeSenha, usuario: str = Depends(usuario_logado)):
    try:
        contas.trocar_senha(usuario, dados.senha_atual, dados.senha_nova)
    except ErroLogin as e:
        raise HTTPException(status_code=401, detail=str(e))
    except ErroConta as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"mensagem": "Senha alterada"}


@app.post("/convites", status_code=201)
def convidar(dados: NovoConvite, response: Response,
             mestre: str = Depends(usuario_ativo)):
    try:
        usuario, senha = contas.convidar(mestre, dados.usuario)
    except SemPermissao as e:
        raise HTTPException(status_code=403, detail=str(e))
    except UsuarioJaExiste as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ErroConta as e:
        raise HTTPException(status_code=400, detail=str(e))

    response.headers["Cache-Control"] = "no-store"   # não guardar esta resposta em cache
    return {
        "usuario": usuario,
        "mestre": mestre,
        "senhaProvisoria": senha,
        "aviso": "Anote e entregue esta senha à pessoa convidada. Ela não será mostrada de novo.",
    }

# ---------- Conhecimentos ----------

class NovoConhecimento(BaseModel):
    nome: str
    descricao: Optional[str] = None
    tags: List[str] = []


@app.get("/")
def inicio():
    return {"mensagem": "Olá, Tython!"}


@app.get("/conhecimentos")
def listar_conhecimentos():
    return listar_registros("conhecimentos")


@app.get("/conhecimentos/{chave}")
def obter_conhecimento(chave: str):
    return exigir_conhecimento(chave)


@app.post("/conhecimentos", status_code=201, dependencies=[Depends(usuario_ativo)])
def criar_conhecimento(novo: NovoConhecimento):
    chave = gerar_chave(novo.nome)
    if not chave:
        raise HTTPException(status_code=400, detail="O nome precisa ter letras ou números")

    try:
        ler_registro("conhecimentos", chave)
    except RegistroNaoEncontrado:
        pass
    else:
        raise HTTPException(status_code=409, detail="Já existe um conhecimento com esse nome")

    registro = {"nome": novo.nome, "tags": novo.tags, "criadoEm": agora()}
    if novo.descricao is not None:
        registro["descricao"] = novo.descricao

    try:
        salvo = salvar_registro("conhecimentos", chave, registro)
    except ErroValidacao as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"chave": chave, **salvo}


# ---------- Interesses (aprender / ensinar) ----------

class NovoInteresse(BaseModel):
    conhecimento: str


def registrar_interesse(colecao, usuario, dados):
    exigir_conhecimento(dados.conhecimento)

    try:
        ler_registro(colecao, dados.conhecimento, usuario)
    except RegistroNaoEncontrado:
        pass
    except ErroValidacao as e:
        raise HTTPException(status_code=400, detail=str(e))
    else:
        raise HTTPException(status_code=409, detail="Interesse já registrado")

    try:
        return salvar_registro(colecao, dados.conhecimento, {
            "conhecimento": dados.conhecimento,
            "criadoEm": agora(),
        }, usuario)
    except ErroValidacao as e:
        raise HTTPException(status_code=422, detail=str(e))


def listar_interesses(colecao, usuario):
    try:
        return listar_registros(colecao, usuario)
    except ErroValidacao as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/eu/aprender", status_code=201)
def quero_aprender(dados: NovoInteresse, usuario: str = Depends(usuario_ativo)):
    return registrar_interesse("aprender", usuario, dados)


@app.post("/eu/ensinar", status_code=201)
def posso_ensinar(dados: NovoInteresse, usuario: str = Depends(usuario_ativo)):
    return registrar_interesse("ensinar", usuario, dados)


@app.get("/usuarios/{usuario}/aprender")
def o_que_quero_aprender(usuario: str):
    return listar_interesses("aprender", usuario)


@app.get("/usuarios/{usuario}/ensinar")
def o_que_posso_ensinar(usuario: str):
    return listar_interesses("ensinar", usuario)


# ---------- A consulta central ----------

@app.get("/conhecimentos/{chave}/pessoas")
def pessoas_do_conhecimento(chave: str):
    exigir_conhecimento(chave)
    return {
        "aprender": usuarios_com_registro("aprender", chave),
        "ensinar": usuarios_com_registro("ensinar", chave),
    }
