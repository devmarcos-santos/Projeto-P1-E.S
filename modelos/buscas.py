"""Gestão de buscas: filtros e ordenação da listagem de imóveis."""

ORDENACOES_VALIDAS = {"menor_preco", "maior_preco"}


def filtrar_imoveis(imoveis, filtros):
  """Devolve só os imóveis que atendem aos filtros escolhidos."""
  tipo = filtros.get("tipo", "").strip()
  quartos = filtros.get("quartos", "").strip()
  banheiros = filtros.get("banheiros", "").strip()

  resultado = []
  for imovel in imoveis:
    if tipo and imovel["tipo"] != tipo:
      continue
    if quartos.isdigit() and int(imovel["quartos"]) < int(quartos):
      continue
    if banheiros.isdigit() and int(imovel["banheiros"]) < int(banheiros):
      continue
    resultado.append(imovel)
  return resultado


def preco_numerico(imovel):
  """Converte o preço do CSV em número. Devolve None se não for válido."""
  try:
    return float(imovel.get("preco", ""))
  except (TypeError, ValueError):
    return None


def ordenar_imoveis(imoveis, ordem):
  """Ordena por preço. Imóveis sem preço válido vão sempre para o final."""
  if ordem not in ORDENACOES_VALIDAS:
    return list(imoveis)  # sem ordenação: mantém a ordem do CSV

  com_preco = [i for i in imoveis if preco_numerico(i) is not None]
  sem_preco = [i for i in imoveis if preco_numerico(i) is None]
  com_preco.sort(key=preco_numerico, reverse=(ordem == "maior_preco"))
  return com_preco + sem_preco
