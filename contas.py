import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timedelta, timezone

from repositorio import NOME_SEGURO, RAIZ

PASTA_PRIVADO = RAIZ / "privado"
PASTA_CONTAS = PASTA_PRIVADO / "contas"
PASTA_SESSOES = PASTA_PRIVADO / "sessoes"

SENHA_MIN = 8
SENHA_MAX = 128
SESSAO_DURACAO = timedelta(days=60)
FORMATO_DATA = "%Y-%m-%dT%H:%M:%SZ"

# Custo do scrypt: quanto maior, mais lento calcular (e mais difícil de quebrar
# por tentativa e erro). Os valores ficam gravados junto do hash.
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


class ErroConta(Exception):
    pass


class ErroLogin(Exception):
    pass


class UsuarioNaoEncontrado(ErroLogin):
    pass


class SenhaIncorreta(ErroLogin):
    pass


def agora():
    return datetime.now(timezone.utc)


# ---------- Arquivos ----------

def _gravar_json(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    # O arquivo já nasce com permissão 600: só o dono lê e escreve.
    fd = os.open(temporario, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(temporario, caminho)


def _ler_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _apagar(caminho):
    try:
        caminho.unlink()
    except FileNotFoundError:
        pass


# ---------- Validação ----------

def _normalizar_usuario(usuario):
    if not isinstance(usuario, str):
        raise ErroConta("usuário inválido")
    usuario = usuario.strip().lower()
    if not NOME_SEGURO.match(usuario):
        raise ErroConta(
            "usuário inválido: use só letras minúsculas, números e hífen (até 64 caracteres)"
        )
    return usuario


def _validar_senha(senha):
    if not isinstance(senha, str) or not (SENHA_MIN <= len(senha) <= SENHA_MAX):
        raise ErroConta(
            f"a senha deve ter entre {SENHA_MIN} e {SENHA_MAX} caracteres"
        )


# ---------- Senhas ----------

def gerar_hash(senha):
    sal = os.urandom(16)
    h = hashlib.scrypt(
        senha.encode("utf-8"), salt=sal,
        n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${sal.hex()}${h.hex()}"


def conferir_hash(senha, guardado):
    try:
        algoritmo, n, r, p, sal_hex, hash_hex = guardado.split("$")
        n, r, p = int(n), int(r), int(p)
        sal = bytes.fromhex(sal_hex)
        esperado = bytes.fromhex(hash_hex)
    except ValueError:
        return False
    if algoritmo != "scrypt":
        return False
    calculado = hashlib.scrypt(
        senha.encode("utf-8"), salt=sal, n=n, r=r, p=p, dklen=len(esperado),
    )
    return hmac.compare_digest(calculado, esperado)


# ---------- Contas ----------

def criar_conta(usuario, senha):
    usuario = _normalizar_usuario(usuario)
    _validar_senha(senha)
    caminho = PASTA_CONTAS / f"{usuario}.json"
    if caminho.exists():
        raise ErroConta("já existe uma conta com esse usuário")
    _gravar_json(caminho, {
        "usuario": usuario,
        "senhaHash": gerar_hash(senha),
        "criadoEm": agora().strftime(FORMATO_DATA),
    })
    return usuario


def autenticar(usuario, senha):
    """Devolve o usuário se a senha estiver certa; senão levanta
    UsuarioNaoEncontrado ou SenhaIncorreta."""
    try:
        usuario = _normalizar_usuario(usuario)
        conta = _ler_json(PASTA_CONTAS / f"{usuario}.json")
    except (ErroConta, FileNotFoundError):
        raise UsuarioNaoEncontrado("Usuário não encontrado") from None

    if not conferir_hash(senha if isinstance(senha, str) else "", conta["senhaHash"]):
        raise SenhaIncorreta("Senha incorreta")
    return usuario


# ---------- Sessões ----------

def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def criar_sessao(usuario):
    token = secrets.token_urlsafe(32)
    expira = agora() + SESSAO_DURACAO
    _gravar_json(PASTA_SESSOES / f"{_hash_token(token)}.json", {
        "usuario": usuario,
        "expiraEm": expira.strftime(FORMATO_DATA),
    })
    return token


def usuario_da_sessao(token):
    """Devolve o usuário dono da sessão, ou None se não existir/expirou."""
    if not isinstance(token, str) or not token:
        return None
    caminho = PASTA_SESSOES / f"{_hash_token(token)}.json"
    try:
        sessao = _ler_json(caminho)
        usuario = sessao["usuario"]
        expira = datetime.strptime(sessao["expiraEm"], FORMATO_DATA)
        expira = expira.replace(tzinfo=timezone.utc)
    except (FileNotFoundError, ValueError, KeyError):
        return None

    conta_existe = (PASTA_CONTAS / f"{usuario}.json").exists()
    if expira < agora() or not conta_existe:
        _apagar(caminho)
        return None
    return usuario


def encerrar_sessao(token):
    if isinstance(token, str) and token:
        _apagar(PASTA_SESSOES / f"{_hash_token(token)}.json")
