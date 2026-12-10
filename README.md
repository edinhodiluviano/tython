# Tython

Rede social local para pequenas comunidades (escolas, clubes, hackerspaces). Nela, as pessoas cadastram **conhecimentos** e marcam se querem **aprender** ou **ensinar** cada um deles, para que quem tem interesses em comum se encontre.

> Projeto em desenvolvimento inicial. Os dados ficam em arquivos JSON legíveis, organizados em pastas e validados por *lexicons*, inspirados no sistema de repositórios do AT Protocol.

## Sumário

1. [Iniciando o Tython a partir do `git clone`](#1-iniciando-o-tython-a-partir-do-git-clone)
2. [Estrutura do projeto](#2-estrutura-do-projeto)

---

## 1. Iniciando o Tython a partir do `git clone`

### Requisitos

- Linux (desenvolvido no Raspberry Pi OS; os comandos valem também para Ubuntu e outras distribuições baseadas em Debian)
- Python 3.13 (qualquer 3.13.x), que já vem no Debian 13 e no Raspberry Pi OS baseado nele
- `git` e `python3-venv`

Confira a versão do Python:

```bash
python3.13 --version
```

Instale o que faltar:

```bash
sudo apt update
sudo apt install git python3.13 python3-venv
```

### Passo a passo

**1. Clone o repositório e entre na pasta:**

```bash
git clone https://github.com/gfth4x07/tython.git
cd tython
```

**2. Crie e ative o ambiente virtual.** Ele é uma "caixa" isolada de bibliotecas só para este projeto, para não bagunçar o Python do sistema:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Quando o ambiente está ativo, aparece `(.venv)` no começo da linha do terminal. **Toda vez que abrir um terminal novo para trabalhar no projeto, repita o `source .venv/bin/activate`.**

**3. Instale o uv dentro do ambiente virtual.** O [uv](https://docs.astral.sh/uv/) é o gerenciador de dependências do projeto. Instalado assim, ele fica só no `.venv/`, e não no sistema:

```bash
pip install uv==0.13.13
```

**4. Instale as dependências** (a lista fica no `pyproject.toml`, e as versões exatas no `uv.lock`):

```bash
uv sync
```

**5. (Opcional) Rode os testes para conferir que tudo funciona:**

```bash
pytest
```

Deve terminar com `passed` e nenhum `failed`. Os testes usam uma pasta temporária e não mexem nos dados do projeto.

**6. Inicie o servidor:**

```bash
uvicorn tython.main:app --host 0.0.0.0 --port 8000
```

Durante o desenvolvimento, acrescente `--reload` para o servidor reiniciar sozinho a cada alteração de código:

```bash
uvicorn tython.main:app --reload --host 0.0.0.0 --port 8000
```

**7. Acesse no navegador:**

- Na própria máquina: <http://localhost:8000>
- Documentação interativa gerada automaticamente (permite testar as rotas): <http://localhost:8000/docs>

**8. Para parar o servidor**, pressione `Ctrl+C` no terminal.

### Acessando de outro computador da rede

O servidor precisa estar rodando com `--host 0.0.0.0` (como nos comandos acima). Descubra o IP da máquina onde ele roda:

```bash
hostname -I
```

E acesse `http://IP-DA-MAQUINA:8000` no navegador de outro computador na mesma rede. Se não abrir e houver firewall ativo, libere a porta:

```bash
sudo ufw allow 8000/tcp
```

> O Tython ainda **não tem login**. Use apenas em rede confiável (como a sua rede local) e não exponha o servidor na internet.

### Atualizando

Dentro da pasta do projeto:

```bash
source .venv/bin/activate
git pull
uv sync
```

E reinicie o servidor. O `uv sync` instala dependências novas, se houver.

### Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| `python3.13 -m venv` falha | Falta o módulo de ambientes virtuais | `sudo apt install python3-venv` |
| `uv: command not found` ou `uvicorn: command not found` | Ambiente virtual não está ativo | `source .venv/bin/activate` |
| `ModuleNotFoundError: No module named 'tython'` | Comando rodado fora da pasta do projeto | `cd tython` e rode de novo |
| A página não abre de outro computador | Servidor escutando só em `127.0.0.1`, firewall ou IP errado | Use `--host 0.0.0.0`, libere a porta e confira o IP com `hostname -I` |
| `Address already in use` | A porta 8000 já está ocupada | Use outra porta, por exemplo `--port 8001` |

---

## 2. Estrutura do projeto

```
tython/
├── tython/                  # código de produção (pacote Python)
│   ├── main.py              # servidor web e rotas
│   ├── config.py            # caminhos das pastas de dados
│   ├── repositorio.py       # leitura/escrita de registros e validação
│   ├── contas.py            # contas, senhas, sessões e convites
│   ├── ui.py                # rotas para User Interface (UI)
│   ├── dados/               # dados do programa (ver abaixo em teste/dados/)
│   │   └── ...
│   ├── templates/           # templates para a UI (HTML)
│   │   ├── base.html
│   │   └── conhecimento.html
│   └── lexicons/            # validador dos dados
│       ├── conhecimento.json
│       └── interesse.json
├── criar_conta.py           # script para criar uma conta pelo terminal
├── limpar_dados.py          # script para apagar o conteúdo de dados/
├── pyproject.toml
├── teste
│   ├── conftest.py
│   ├── gerar_teste.py
│   ├── test_*.py            # arquivos de teste automatizados
│   └── dados/               # dados de exemplo para teste da plataforma
│       ├── privado/         # pasta privada infomrações de login
│       │   └── contas/
│       │       ├── ana.json
│       │       ├── bruno.json
│       │       └── carla.json
│       └── publico/         # dados publicos 
│           ├── conhecimentos
│           │   ├── eletronica-basica.json
│           │   ├── openscad.json
│           │   ├── python.json
│           │   └── soldagem.json
│           └── usuarios
│               ├── ana
│               │   ├── aprender
│               │   │   └── eletronica-basica.json
│               │   └── ensinar
│               │       ├── openscad.json
│               │       └── python.json
│               ├── ...
└── uv.lock
```

Pastas criadas localmente e ignoradas pelo git: `.venv/` (ambiente virtual) e `__pycache__/` (cache do Python).

### Arquivos de código

| Arquivo | Função |
|---|---|
| `tython/main.py` | Define o servidor web (FastAPI) e as rotas que o navegador acessa. Não guarda regras de validação: delega isso ao `tython/repositorio.py`. |
| `tython/repositorio.py` | Salva, lê e lista registros nas pastas de `dados/`, valida cada um contra o lexicon correspondente e protege contra nomes de arquivo perigosos. É onde a lista de coleções (`COLECOES`) é definida. |
| `teste/` | Testes automatizados, rodados com `pytest`. Usam uma pasta temporária, então não apagam nem alteram dados. |
| `limpar_dados.py` | Apaga o conteúdo de `dados/`. Rodado direto, pede que se digite `APAGAR` para confirmar. Também exporta a função `limpar_dados()`, que tem um teste em `teste/test_repositorio.py`. |

Para apagar os dados manualmente:

```bash
python limpar_dados.py
```

### `tython/lexicons/`

Cada arquivo descreve **como é** um tipo de registro: quais campos existem, quais são obrigatórios, tipos e limites. O formato é inspirado nos lexicons do AT Protocol:

```json
{
  "lexicon": 1,
  "id": "tython.interesse",
  "defs": {
    "main": {
      "type": "record",
      "record": {
        "type": "object",
        "required": ["conhecimento", "criadoEm"],
        "properties": {
          "conhecimento": { "type": "string", "maxLength": 64 },
          "criadoEm": { "type": "string", "format": "datetime" }
        }
      }
    }
  }
}
```

Tipos de campo que o validador entende hoje: `object`, `string` (com `maxLength`, `enum` e `format: datetime`), `array` (com `maxLength` e `items`) e `integer`.

### `dados/`

É a **fonte da verdade** do Tython: tudo o que as pessoas cadastram vira um arquivo JSON legível, num caminho previsível.

| Coleção | Onde fica | Lexicon | O que guarda |
|---|---|---|---|
| `conhecimentos` | `dados/conhecimentos/<chave>.json` | `conhecimento` | Um conhecimento, compartilhado por toda a comunidade (ex.: OpenSCAD). |
| `aprender` | `dados/usuarios/<usuario>/aprender/<chave>.json` | `interesse` | Uma pessoa quer aprender um conhecimento. |
| `ensinar` | `dados/usuarios/<usuario>/ensinar/<chave>.json` | `interesse` | Uma pessoa pode ensinar um conhecimento. |

Como ler um caminho: em `dados/usuarios/ana/ensinar/openscad.json`, a coleção é `ensinar`, o usuário é `ana` e a chave (que é também o nome do conhecimento) é `openscad`.

Exemplo de registro (`dados/usuarios/ana/ensinar/openscad.json`):

```json
{
  "$type": "tython.interesse",
  "conhecimento": "openscad",
  "criadoEm": "2026-12-06T10:05:00Z"
}
```

O `$type` é preenchido automaticamente com o `id` do lexicon, para cada arquivo dizer a que tipo pertence mesmo fora do sistema.

**Regras gerais:**

- Nomes de pastas de usuário e chaves de registro aceitam apenas letras, números e hífen, com até 64 caracteres, começando por letra ou número. Isso impede que alguém escreva fora de `dados/` (ataque de *path traversal*).
- Uma pessoa pode ter o mesmo conhecimento em `aprender` e em `ensinar`: os dois registros são independentes, e cada pasta guarda exatamente o que a pessoa declarou.
- Datas seguem o formato `AAAA-MM-DDTHH:MM:SSZ`, em UTC.
- Cada arquivo é gravado primeiro num `.tmp` e depois renomeado, para que uma queda de energia nunca deixe um JSON cortado pela metade.
- Por enquanto `dados/` é versionada no git, como exemplo funcional. Quando o Tython for usado com pessoas reais, ela deve deixar de ser versionada.

### `privado/` (futuro)

Reservada para contas e senhas (sempre como *hash*, nunca em texto puro). Está no `.gitignore` e **nunca deve ser publicada**. Ainda não existe no repositório porque o git não registra pastas vazias.
