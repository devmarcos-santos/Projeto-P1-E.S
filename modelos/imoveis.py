"""Gestão de imóveis: leitura, busca, validação e gravação no CSV."""
import csv

from modelos.arquivos import CSV_IMOVEIS, trava_csv
from modelos.imagens import EXTENSOES_FOTO, salvar_foto

CAMPOS_IMOVEL = ["id", "titulo", "tipo", "bairro", "cidade", "preco",
                 "quartos", "banheiros", "area", "imagem", "destaque"]


def carregar_imoveis():
  """Lê o CSV de imóveis. Retorna (lista de imóveis, mensagem de erro ou None)."""
  try:
    with open(CSV_IMOVEIS, newline="", encoding="utf-8") as arquivo:
      return list(csv.DictReader(arquivo)), None
  except FileNotFoundError:
    return [], "O arquivo de imóveis não foi encontrado."
  except (csv.Error, UnicodeDecodeError):
    return [], "Não foi possível ler o arquivo de imóveis."


# Leitura do CSV na inicialização da aplicação.
IMOVEIS, ERRO_IMOVEIS = carregar_imoveis()


def carregar_destaques(imoveis, limite=4):
  """Devolve até `limite` imóveis marcados como destaque no CSV."""
  destaques = []
  for imovel in imoveis:
    if len(destaques) == limite:
      break
    if imovel.get("destaque", "").strip().lower() == "sim":
      destaques.append(imovel)
  return destaques


def buscar_imovel(id_imovel):
  """Procura um imóvel pelo id. Devolve None se não existir."""
  for imovel in IMOVEIS:
    if imovel["id"] == id_imovel:
      return imovel
  return None


def validar_imovel(form, foto):
  """Devolve uma lista de mensagens de erro. Lista vazia = tudo certo."""
  erros = []

  obrigatorios = {
    "anuncio_titulo": "Título", "imovel_tipo": "Tipo",
    "imovel_bairro": "Bairro", "imovel_cidade": "Cidade",
    "imovel_rua": "Rua", "imovel_estado": "Estado",
  }
  for campo, nome in obrigatorios.items():
    if not form.get(campo, "").strip():
      erros.append(f"Preencha o campo {nome}.")

  try:
    if float(form.get("anuncio_preco", "")) < 0:
      erros.append("O preço não pode ser negativo.")
  except ValueError:
    erros.append("Informe um preço válido.")

  for campo, nome in [("imovel_quartos", "Quartos"), ("imovel_banheiros", "Banheiros")]:
    valor = form.get(campo, "")
    if not valor.isdigit():
      erros.append(f"{nome} deve ser um número inteiro.")

  area = form.get("imovel_area", "")
  if not area.isdigit() or int(area) < 1:
    erros.append("A área deve ser um número maior que zero.")

  cep = form.get("imovel_cep", "").replace("-", "")
  if not (cep.isdigit() and len(cep) == 8):
    erros.append("Informe um CEP com 8 números.")

  if "@" not in form.get("usuario_email", ""):
    erros.append("Informe um e-mail válido.")

  if foto is None or foto.filename == "":
    erros.append("Envie pelo menos uma foto do imóvel.")
  elif foto.filename.rsplit(".", 1)[-1].lower() not in EXTENSOES_FOTO:
    erros.append("A foto deve ser JPG, PNG ou WEBP.")

  return erros


def salvar_imovel(form, foto):
  """Grava o imóvel no CSV e na lista em memória. Devolve o id do novo imóvel."""
  with trava_csv:
    # O próximo id é o maior id que já existe + 1.
    novo_id = str(max((int(imovel["id"]) for imovel in IMOVEIS), default=0) + 1)

    imovel = {
      "id": novo_id,
      "titulo": form.get("anuncio_titulo", "").strip(),
      "tipo": form.get("imovel_tipo", "").strip(),
      "bairro": form.get("imovel_bairro", "").strip(),
      "cidade": form.get("imovel_cidade", "").strip(),
      "preco": form.get("anuncio_preco", "").strip(),
      "quartos": form.get("imovel_quartos", "").strip(),
      "banheiros": form.get("imovel_banheiros", "").strip(),
      "area": form.get("imovel_area", "").strip(),
      "imagem": salvar_foto(foto, novo_id),
      "destaque": "nao",
    }

    with open(CSV_IMOVEIS, "a", newline="", encoding="utf-8") as arquivo:
      writer = csv.DictWriter(arquivo, fieldnames=CAMPOS_IMOVEL)
      writer.writerow(imovel)
    # O CSV só é lido quando o app abre, então atualizamos a lista na memória também.
    IMOVEIS.append(imovel)

  return novo_id
