import re
import unicodedata
from datetime import datetime, timezone


def agora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gerar_chave(texto):
    """'Eletrônica Básica' -> 'eletronica-basica'"""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    chave = re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")
    return chave[:64].strip("-")