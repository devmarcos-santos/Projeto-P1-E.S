"""Rotas de usuários: cadastro, login e logout."""
import re

from flask import flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from modelos.autenticacao import destino_seguro, validar_login
from modelos.usuarios import buscar_usuario_por_email, salvar_usuario, validar_usuario


def registrar(app):

  @app.route("/cadastro", methods=["GET", "POST"])
  def cadastrar_usuario():
    if request.method == "GET":
      return render_template("cadastro_usuario.html", dados={})

    if request.form.get("site"):  # honeypot
      flash("Não foi possível enviar o formulário.", "erro")
      return render_template("cadastro_usuario.html", dados={}), 400

    erros = validar_usuario(request.form)
    if erros:
      for erro in erros:
        flash(erro, "erro")
      return render_template("cadastro_usuario.html", dados=request.form), 400

    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip().lower()
    telefone = re.sub(r"\D", "", request.form.get("telefone", ""))
    senha = request.form.get("senha", "")

    if salvar_usuario(nome, email, telefone, senha) is None:
      flash("Este e-mail já está cadastrado.", "erro")
      return render_template("cadastro_usuario.html", dados=request.form), 400

    flash("Conta criada com sucesso! Faça login.", "sucesso")
    return redirect(url_for("login"))

  @app.route("/login", methods=["GET", "POST"])
  def login():
    if "usuario_id" in session:
      return redirect(url_for("index"))
    if request.method == "GET":
      return render_template("login.html")

    erros = validar_login(request.form)
    if erros:
      for erro in erros:
        flash(erro, "erro")
      return render_template("login.html"), 400

    email = request.form.get("email", "").strip().lower()
    senha = request.form.get("senha", "")

    usuario = buscar_usuario_por_email(email)

    # Mensagem única: não revela se o e-mail existe ou se foi a senha que errou.
    if usuario is None or not check_password_hash(usuario["senha_hash"], senha):
      flash("E-mail ou senha incorretos.", "erro")
      return render_template("login.html"), 401

    session.clear()
    session.permanent = True
    session["usuario_id"] = usuario["id"]
    session["usuario_nome"] = usuario["nome"]

    flash(f"Bem-vindo(a), {usuario['nome']}!", "sucesso")
    return redirect(destino_seguro(request.args.get("next")))

  @app.route("/sair", methods=["POST"])
  def sair():
    session.clear()
    flash("Você saiu da sua conta.", "sucesso")
    return redirect(url_for("index"))
