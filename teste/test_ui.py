from tython.repositorio import salvar_registro

DATA = "2026-01-01T00:00:00Z"


def _interesse(colecao, usuario, chave="openscad"):
    salvar_registro(colecao, chave, {"conhecimento": chave, "criadoEm": DATA}, usuario=usuario)


def test_pagina_conhecimento_e_publica(cliente, pasta_dados):
    """DADO um conhecimento com descrição e tags, e duas pessoas interessadas
    QUANDO alguém SEM LOGIN abre /ui/conhecimentos/openscad
    ENTÃO a página mostra nome, descrição, tags e as pessoas em suas colunas"""
    # preparação
    salvar_registro("conhecimentos", "openscad", {
        "nome": "OpenSCAD", "descricao": "Modelagem 3D usando código",
        "tags": ["3d", "programacao"], "criadoEm": DATA,
    })
    _interesse("aprender", "ana")
    _interesse("ensinar", "bruno")

    # execução
    resposta = cliente.get("/ui/conhecimentos/openscad")

    # verificação
    html = resposta.text
    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("text/html")
    assert "<h1>OpenSCAD</h1>" in html
    assert "Modelagem 3D usando código" in html
    assert "<li>3d</li>" in html and "<li>programacao</li>" in html
    antes_de_ensinar, depois = html.split('id="ensinar"')
    assert "ana" in antes_de_ensinar and "bruno" not in antes_de_ensinar
    assert "bruno" in depois and "ana" not in depois


def test_pagina_sem_pessoas(cliente, conhecimento_openscad):
    """DADO um conhecimento que ninguém marcou
    QUANDO a página é aberta
    ENTÃO as duas colunas avisam que não há ninguém por enquanto"""
    # execução
    resposta = cliente.get("/ui/conhecimentos/openscad")

    # verificação
    assert resposta.status_code == 200
    assert resposta.text.count("Ninguém por enquanto.") == 2


def test_pagina_escapa_html(cliente, pasta_dados):
    """DADO um conhecimento cujo nome contém HTML
    QUANDO a página é aberta
    ENTÃO o HTML aparece como texto e não é executado"""
    # preparação
    salvar_registro("conhecimentos", "xss", {
        "nome": "<script>alert(1)</script>", "criadoEm": DATA,
    })

    # execução
    html = cliente.get("/ui/conhecimentos/xss").text

    # verificação
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_pagina_recusa(cliente):
    """DADO uma pasta de dados vazia
    QUANDO se abre um conhecimento que não existe ou com chave inválida
    ENTÃO o servidor responde 404 ou 400"""
    assert cliente.get("/ui/conhecimentos/nao-existe").status_code == 404
    assert cliente.get("/ui/conhecimentos/chave_invalida").status_code == 400
