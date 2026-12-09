"""Gestão de contatos: mensagens enviadas ao anunciante de um imóvel."""
import csv
import os
from datetime import datetime

from modelos.arquivos import CSV_CONTATOS, trava_csv

CAMPOS_CONTATO = ["data", "imovel_id", "nome", "email", "telefone", "mensagem"]


def salvar_contato(imovel_id, nome, email, telefone, mensagem):
  """Grava a mensagem de contato no CSV (cria o arquivo com cabeçalho se preciso)."""
  # Limita o tamanho para ninguém lotar o arquivo.
  nome, email = nome[:100], email[:150]
  telefone, mensagem = telefone[:20], mensagem[:1000]

  with trava_csv:
    novo = not os.path.exists(CSV_CONTATOS)
    with open(CSV_CONTATOS, "a", newline="", encoding="utf-8") as arquivo:
      writer = csv.DictWriter(arquivo, fieldnames=CAMPOS_CONTATO)
      if novo:
        writer.writeheader()
      writer.writerow({
        "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "imovel_id": imovel_id,
        "nome": nome,
        "email": email,
        "telefone": telefone,
        "mensagem": mensagem,
      })
