"""Rotas de contato com o anunciante."""
from flask import abort, flash, redirect, render_template, request, url_for

from modelos.contatos import salvar_contato
from modelos.imoveis import buscar_imovel


def registrar(app):

  @app.route("/contato", methods=["POST"])
  def enviar_contato():
    imovel_id = request.form.get("imovel_id", "").strip()
    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip()
    telefone = request.form.get("telefone", "").strip()
    mensagem = request.form.get("mensagem", "").strip()

    # Validação no servidor.
    if buscar_imovel(imovel_id) is None:
      abort(404)
    if not nome or "@" not in email:
      flash("Preencha o nome e um e-mail válido.", "erro")
      return redirect(url_for("detalhes_imovel", id_imovel=imovel_id))

    salvar_contato(imovel_id, nome, email, telefone, mensagem)
    return redirect(url_for("obrigado", id_imovel=imovel_id))

  @app.route("/obrigado/<id_imovel>")
  def obrigado(id_imovel):
    imovel = buscar_imovel(id_imovel)
    if imovel is None:
      abort(404)
    return render_template("obrigado.html", imovel=imovel)
