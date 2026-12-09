"""Rotas das páginas gerais: início, financiamento, empreendimentos e erros."""
from flask import flash, render_template

from modelos.imoveis import ERRO_IMOVEIS, IMOVEIS, carregar_destaques


def registrar(app):

  @app.route("/")
  def index():
    if ERRO_IMOVEIS:
      flash(ERRO_IMOVEIS, "erro")
    return render_template("index.html", destaques=carregar_destaques(IMOVEIS))

  @app.route("/financiamento")
  def financiamento():
    return render_template("financiamento.html")

  @app.route("/empreendimentos")
  def empreendimentos():
    return render_template("empreendimentos.html")

  @app.errorhandler(404)
  def pagina_nao_encontrada(erro):
    return render_template(
      "erro.html",
      titulo="Página não encontrada",
      mensagem="A página que você procurou não existe ou ainda está em construção.",
    ), 404

  @app.errorhandler(500)
  def erro_interno(erro):
    return render_template(
      "erro.html",
      titulo="Algo deu errado",
      mensagem="Ocorreu um erro inesperado. Tente novamente em alguns instantes.",
    ), 500
