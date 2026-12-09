"""Gestão de imagens: fotos dos imóveis salvas em static/images/imoveis."""
import os

from modelos.arquivos import PASTA_PROJETO

PASTA_FOTOS = os.path.join(PASTA_PROJETO, "static", "images", "imoveis")
EXTENSOES_FOTO = {"jpg", "jpeg", "png", "webp"}


def salvar_foto(arquivo, id_imovel):
  """Salva a foto em static/images/imoveis e devolve o caminho para o CSV."""
  if arquivo is None or arquivo.filename == "":
    return ""
  extensao = arquivo.filename.rsplit(".", 1)[-1].lower()
  nome = f"imovel-{id_imovel}.{extensao}"
  os.makedirs(PASTA_FOTOS, exist_ok=True)  # cria a pasta se ela não existir
  arquivo.save(os.path.join(PASTA_FOTOS, nome))
  return f"images/imoveis/{nome}"
