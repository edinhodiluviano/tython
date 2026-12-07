import re
import unicodedata
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from repositorio import (
    salvar_registro, ler_registro, listar_registros, usuarios_com_registro,
    ErroValidacao, RegistroNaoEncontrado,
)

app = FastAPI(title="Tython")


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


@app.post("/conhecimentos", status_code=201)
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


@app.post("/usuarios/{usuario}/aprender", status_code=201)
def quero_aprender(usuario: str, dados: NovoInteresse):
    return registrar_interesse("aprender", usuario, dados)


@app.post("/usuarios/{usuario}/ensinar", status_code=201)
def posso_ensinar(usuario: str, dados: NovoInteresse):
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
