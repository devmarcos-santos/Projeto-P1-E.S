"""Camada Controller: rotas da aplicação, separadas por assunto."""
from rotas import contatos, imoveis, paginas, usuarios


def registrar_rotas(app):
  """Liga todas as rotas ao app Flask."""
  paginas.registrar(app)
  imoveis.registrar(app)
  usuarios.registrar(app)
  contatos.registrar(app)
