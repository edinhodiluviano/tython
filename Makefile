# Rode sempre a partir da raiz do projeto (onde está este arquivo).
# Usa as ferramentas do .venv/ direto, sem precisar ativar o ambiente.

VENV := .venv/bin

.PHONY: run dev test

run:  ## Inicia o servidor
	$(VENV)/uvicorn tython.main:app --host 0.0.0.0 --port 8000

dev:  ## Inicia o servidor recarregando a cada alteração no código
	$(VENV)/uvicorn tython.main:app --reload --host 0.0.0.0 --port 8000

test:  ## Roda os testes
	$(VENV)/pytest
