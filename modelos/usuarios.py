"""Gestão de usuários: cadastro, validação e gravação no CSV."""
import csv
import os
import re
from datetime import datetime

from werkzeug.security import generate_password_hash

from modelos.arquivos import CSV_USUARIOS, trava_csv

CAMPOS_USUARIO = ["id", "data", "nome", "email", "telefone", "senha_hash"]
REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def limpar(texto):
  """Impede que o Excel execute fórmulas digitadas pelo usuário."""
  texto = texto.strip()
  if texto and texto[0] in "=+-@":
    texto = "'" + texto
  return texto


def carregar_usuarios():
  if not os.path.exists(CSV_USUARIOS):
    return []
  with open(CSV_USUARIOS, newline="", encoding="utf-8-sig") as f:
    return list(csv.DictReader(f))


def buscar_usuario_por_email(email):
  email = email.strip().lower()
  for usuario in carregar_usuarios():
    if usuario["email"] == email:
      return usuario
  return None


def salvar_usuario(nome, email, telefone, senha):
  """Grava o usuário no CSV. Retorna o usuário salvo, ou None se o e-mail já existe."""
  email = email.strip().lower()

  with trava_csv:
    usuarios = carregar_usuarios()

    if any(u["email"] == email for u in usuarios):
      return None

    novo_id = max((int(u["id"]) for u in usuarios), default=0) + 1
    usuario = {
      "id": novo_id,
      "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
      "nome": limpar(nome),
      "email": email,
      "telefone": limpar(telefone),
      "senha_hash": generate_password_hash(senha),
    }

    arquivo_novo = not os.path.exists(CSV_USUARIOS)
    os.makedirs(os.path.dirname(CSV_USUARIOS), exist_ok=True)
    with open(CSV_USUARIOS, "a", newline="", encoding="utf-8-sig") as f:
      writer = csv.DictWriter(f, fieldnames=CAMPOS_USUARIO)
      if arquivo_novo:
        writer.writeheader()
      writer.writerow(usuario)

    return usuario


def validar_usuario(form):
  """Devolve uma lista de mensagens de erro. Lista vazia = tudo certo."""
  erros = []

  nome = form.get("nome", "").strip()
  email = form.get("email", "").strip().lower()
  telefone = re.sub(r"\D", "", form.get("telefone", ""))  # só os dígitos
  senha = form.get("senha", "")
  confirmar = form.get("confirmar_senha", "")

  # Nome
  if len(nome) < 3:
    erros.append("O nome deve ter pelo menos 3 caracteres.")
  elif len(nome) > 100:
    erros.append("O nome deve ter no máximo 100 caracteres.")
  elif not any(c.isalpha() for c in nome):
    erros.append("O nome deve conter letras.")

  # E-mail
  if not REGEX_EMAIL.match(email):
    erros.append("Informe um e-mail válido (exemplo: nome@email.com).")
  elif len(email) > 150:
    erros.append("O e-mail deve ter no máximo 150 caracteres.")

  # Telefone (opcional): DDD + número = 10 ou 11 dígitos
  if telefone and len(telefone) not in (10, 11):
    erros.append("Informe o telefone com DDD (10 ou 11 números).")

  # Senha
  if len(senha) < 8:
    erros.append("A senha precisa ter no mínimo 8 caracteres.")
  elif len(senha) > 128:
    erros.append("A senha deve ter no máximo 128 caracteres.")
  elif not (any(c.isalpha() for c in senha) and any(c.isdigit() for c in senha)):
    erros.append("A senha deve conter letras e números.")
  elif senha.lower() == email:
    erros.append("A senha não pode ser igual ao e-mail.")

  if senha != confirmar:
    erros.append("As senhas não coincidem.")

  # Termo LGPD
  if not form.get("aceite_lgpd"):
    erros.append("É necessário aceitar o termo de uso dos dados.")

  return erros
