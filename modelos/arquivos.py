"""Caminhos dos arquivos de dados usados pela aplicação."""
import os
from threading import Lock

PASTA_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_DADOS = os.path.join(PASTA_PROJETO, "data")

CSV_IMOVEIS = os.path.join(PASTA_DADOS, "imoveis.csv")
CSV_CONTATOS = os.path.join(PASTA_DADOS, "contatos.csv")
CSV_USUARIOS = os.path.join(PASTA_DADOS, "usuarios.csv")

# Evita que dois envios ao mesmo tempo escrevam nos arquivos CSV juntos.
trava_csv = Lock()
