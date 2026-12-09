"""Imobiliária P1 — ponto de entrada da aplicação Flask.

Organização (MVC):
- templates/ e static/  -> View (páginas HTML, CSS e imagens)
- rotas/                -> Controller (rotas que recebem as requisições)
- modelos/              -> Model (regras e leitura/gravação dos arquivos CSV)
"""
import os
from datetime import timedelta

from flask import Flask

from modelos.autenticacao import usuario_logado
from rotas import registrar_rotas

app = Flask(__name__)
# A sessão do Flask (usada no login e nas mensagens flash) precisa de uma chave secreta.
app.secret_key = os.environ.get("SECRET_KEY", "chave-de-desenvolvimento")
app.config.update(
  SESSION_COOKIE_HTTPONLY=True,
  SESSION_COOKIE_SAMESITE="Lax",
  PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)


@app.template_filter("reais")
def formatar_reais(valor):
  """Formata o preço no padrão brasileiro: 850000 -> R$ 850.000."""
  try:
    numero = f"{float(valor):,.0f}".replace(",", ".")
  except (TypeError, ValueError):
    return "Preço sob consulta"
  return f"R$ {numero}"


@app.context_processor
def injetar_usuario():
  """Deixa `usuario` disponível em todos os templates."""
  return {"usuario": usuario_logado()}


registrar_rotas(app)

if __name__ == "__main__":
  app.run(debug=True)
