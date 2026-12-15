"""Teste de carga (performance) com Locust.

Simula pessoas navegando e marcando interesses ao mesmo tempo. Espera um
servidor JÁ rodando com os dados demo carregados (make demo + make run):

    make carga                      # dashboard em http://localhost:8089
    make carga usuarios=100 tempo=2m host=http://192.168.0.10:8000

Atenção: as tarefas de escrita gravam interesses nos dados do servidor.
Não rode contra dados/ de verdade.
"""
import random
import tarfile
from pathlib import Path

from locust import HttpUser, between, task

ARQUIVO_DEMO = Path(__file__).resolve().parents[2] / "dados-demo.tar.gz"

# Senhas das contas demo (ver README).
SENHAS_ESPECIAIS = {"ana": "demo-ana-123", "bruno": "demo-bruno-123", "carla": "demo-carla-123"}
SENHA_PADRAO = "demo-123456"


def contas_demo():
    with tarfile.open(ARQUIVO_DEMO) as tar:
        return sorted(
            Path(nome).stem for nome in tar.getnames()
            if nome.startswith("privado/contas/") and nome.endswith(".json")
        )


CONTAS = contas_demo()


class Pessoa(HttpUser):
    # Pausa entre uma ação e outra, como uma pessoa de verdade.
    wait_time = between(1, 3)

    def on_start(self):
        self.usuario = random.choice(CONTAS)
        senha = SENHAS_ESPECIAIS.get(self.usuario, SENHA_PADRAO)
        self.client.post("/login", json={"usuario": self.usuario, "senha": senha})
        # GET /conhecimentos devolve {chave: registro}.
        self.chaves = list(self.client.get("/conhecimentos").json())

    def _chave(self):
        return random.choice(self.chaves)

    # ---------- Leitura (o mais comum) ----------

    @task(5)
    def pagina_inicial(self):
        self.client.get("/")

    @task(4)
    def pagina_conhecimento(self):
        self.client.get(f"/ui/conhecimentos/{self._chave()}", name="/ui/conhecimentos/[chave]")

    @task(3)
    def pagina_pessoa(self):
        self.client.get(f"/ui/pessoas/{random.choice(CONTAS)}", name="/ui/pessoas/[usuario]")

    @task(2)
    def arvore_de_convites(self):
        self.client.get("/ui/convites")

    @task(3)
    def pessoas_do_conhecimento(self):
        self.client.get(f"/conhecimentos/{self._chave()}/pessoas",
                        name="/conhecimentos/[chave]/pessoas")

    @task(2)
    def listar_conhecimentos(self):
        self.client.get("/conhecimentos")

    @task(1)
    def eu(self):
        self.client.get("/eu")

    # ---------- Escrita ----------

    @task(1)
    def quero_aprender(self):
        self._registrar_interesse("aprender")

    @task(1)
    def posso_ensinar(self):
        self._registrar_interesse("ensinar")

    def _registrar_interesse(self, colecao):
        with self.client.post(f"/eu/{colecao}", json={"conhecimento": self._chave()},
                              catch_response=True) as resposta:
            # 409 = interesse já registrado: esperado quando a mesma pessoa repete.
            if resposta.status_code in (201, 409):
                resposta.success()
