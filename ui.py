from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from tython.repositorio import (
    ErroValidacao, RegistroNaoEncontrado,
    ler_registro, usuarios_com_registro,
)

templates = Jinja2Templates(directory=Path(__file__).resolve().parent / "templates")

router = APIRouter(prefix="/ui")


@router.get("/conhecimentos/{chave}", response_class=HTMLResponse)
def pagina_conhecimento(request: Request, chave: str):
    """Página PÚBLICA: nome, descrição, tags e quem quer aprender / pode ensinar."""
    try:
        conhecimento = ler_registro("conhecimentos", chave)
    except RegistroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Conhecimento não encontrado")
    except ErroValidacao as e:
        raise HTTPException(status_code=400, detail=str(e))

    return templates.TemplateResponse(request, "conhecimento.html", {
        "conhecimento": conhecimento,
        "aprender": usuarios_com_registro("aprender", chave),
        "ensinar": usuarios_com_registro("ensinar", chave),
    })
