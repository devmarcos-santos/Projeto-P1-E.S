"""Rotas dos imóveis: listagem com filtros, detalhes e publicação."""
from flask import abort, flash, redirect, render_template, request, url_for

from modelos.autenticacao import login_obrigatorio
from modelos.buscas import ORDENACOES_VALIDAS, filtrar_imoveis, ordenar_imoveis
from modelos.imoveis import ERRO_IMOVEIS, IMOVEIS, buscar_imovel, salvar_imovel, validar_imovel


def registrar(app):

  @app.route("/imoveis")
  def listar_imoveis():
    if ERRO_IMOVEIS:
      flash(ERRO_IMOVEIS, "erro")

    imoveis = filtrar_imoveis(IMOVEIS, request.args)

    ordem = request.args.get("ordenar", "")
    if ordem not in ORDENACOES_VALIDAS:
      ordem = ""  # valor desconhecido na URL é ignorado

    imoveis = ordenar_imoveis(imoveis, ordem)
    return render_template("imoveis.html", imoveis=imoveis, ordem=ordem)

  @app.route("/imoveis/<id_imovel>")
  def detalhes_imovel(id_imovel):
    imovel = buscar_imovel(id_imovel)
    if imovel is None:
      abort(404)
    return render_template("detalhes_imovel.html", imovel=imovel)

  @app.route("/cadastrar_imovel")
  @login_obrigatorio
  def cadastrar_imovel():
    return render_template("publicar.html")

  @app.route("/enviar_dados", methods=["POST"])
  @login_obrigatorio
  def enviar_dados():
    foto = request.files.get("usuario_fotos")
    erros = validar_imovel(request.form, foto)
    if erros:
      for erro in erros:
        flash(erro, "erro")
      return redirect(url_for("cadastrar_imovel"))

    novo_id = salvar_imovel(request.form, foto)
    flash("Imóvel publicado com sucesso!", "sucesso")
    return redirect(url_for("detalhes_imovel", id_imovel=novo_id))
