"""Gestão de autenticação: login, sessão e proteção de páginas."""
from functools import wraps
from urllib.parse import urlparse

from flask import flash, redirect, request, session, url_for

from modelos.usuarios import REGEX_EMAIL, carregar_usuarios


def validar_login(form):
  """Valida o formato dos campos. Lista vazia = pode tentar autenticar."""
  erros = []

  email = form.get("email", "").strip().lower()
  senha = form.get("senha", "")

  if not email:
    erros.append("Informe seu e-mail.")
  elif not REGEX_EMAIL.match(email) or len(email) > 150:
    erros.append("Informe um e-mail válido.")

  if not senha:
    erros.append("Informe sua senha.")
  elif len(senha) > 128:
    erros.append("Senha inválida.")

  return erros


def usuario_logado():
  """Devolve o usuário da sessão, ou None."""
  usuario_id = session.get("usuario_id")
  if usuario_id is None:
    return None
  for usuario in carregar_usuarios():
    if str(usuario["id"]) == str(usuario_id):
      return usuario
  session.clear()  # o usuário não existe mais no CSV
  return None


def destino_seguro(url):
  """Só aceita caminhos internos (/algo), nunca endereços de outros sites."""
  if not url:
    return url_for("index")
  partes = urlparse(url)
  if partes.netloc or partes.scheme or not url.startswith("/") or url.startswith("//"):
    return url_for("index")
  return url


def login_obrigatorio(rota):
  """Decorador: manda para o login quem não estiver autenticado."""
  @wraps(rota)
  def protegida(*args, **kwargs):
    if "usuario_id" not in session:
      flash("Faça login para acessar esta página.", "erro")
      return redirect(url_for("login", next=request.path))
    return rota(*args, **kwargs)
  return protegida
