import csv
import os
from datetime import datetime, timedelta
from threading import Lock
import re
from functools import wraps
from urllib.parse import urlparse

from flask import Flask, flash, abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
# A sessão do Flask (usada pelas mensagens flash) precisa de uma chave secreta.
app.secret_key = os.environ.get("SECRET_KEY", "chave-de-desenvolvimento")
app.config.update(
  SESSION_COOKIE_HTTPONLY=True,     
  SESSION_COOKIE_SAMESITE="Lax",     
  # SESSION_COOKIE_SECURE=True,      
  PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

CSV_IMOVEIS = os.path.join(app.root_path, "data", "imoveis.csv")
CSV_CONTATOS = os.path.join(app.root_path, "data", "contatos.csv")
ARQ_USUARIOS = os.path.join(app.root_path, "data", "usuarios.csv")
CAMPOS_CONTATO = ["data", "imovel_id", "nome", "email", "telefone", "mensagem"]
CAMPOS_USUARIO = ["id", "data", "nome", "email", "telefone", "senha_hash"]
# Evita que dois envios ao mesmo tempo escrevam nos arquivos CSV juntos.
trava_csv = Lock()
CAMPOS_IMOVEL = ["id", "titulo", "tipo", "bairro", "cidade", "preco",
                 "quartos", "banheiros", "area", "imagem", "destaque"]

PASTA_FOTOS = os.path.join(app.root_path, "static", "images", "imoveis")



def carregar_imoveis():
  """Lê o CSV de imóveis. Retorna (lista de imóveis, mensagem de erro ou None)."""
  try:
    with open(CSV_IMOVEIS, newline="", encoding="utf-8") as arquivo:
      return list(csv.DictReader(arquivo)), None
  except FileNotFoundError:
    return [], "O arquivo de imóveis não foi encontrado."
  except (csv.Error, UnicodeDecodeError):
    return [], "Não foi possível ler o arquivo de imóveis."


def carregar_destaques(imoveis, limite=4):
  destaques = []
  for imovel in imoveis:
    if len(destaques) == limite:
      break
    if imovel.get("destaque", "").strip().lower() == "sim":
      destaques.append(imovel)
  return destaques

ORDENACOES_VALIDAS = {"menor_preco", "maior_preco"}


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

def buscar_imovel(id_imovel):
  for imovel in IMOVEIS:
    if imovel["id"] == id_imovel:
      return imovel
  return None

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

def salvar_foto(arquivo, id_imovel):
  """Salva a foto em static/images/imoveis e devolve o caminho para o CSV."""
  if arquivo is None or arquivo.filename == "":
    return ""
  extensao = arquivo.filename.rsplit(".", 1)[-1].lower()
  nome = f"imovel-{id_imovel}.{extensao}"
  os.makedirs(PASTA_FOTOS, exist_ok=True)  # cria a pasta se ela não existir
  arquivo.save(os.path.join(PASTA_FOTOS, nome))
  return f"images/imoveis/{nome}"

EXTENSOES_FOTO = {"jpg", "jpeg", "png", "webp"}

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


# Leitura do CSV na inicialização da aplicação.
IMOVEIS, ERRO_IMOVEIS = carregar_imoveis()


@app.template_filter("reais")
def formatar_reais(valor):
  try:
    numero = f"{float(valor):,.0f}".replace(",", ".")
  except (TypeError, ValueError):
    return "Preço sob consulta"
  return f"R$ {numero}"
#login obrigatório
def login_obrigatorio(rota):
  """Decorador: manda para o login quem não estiver autenticado."""
  @wraps(rota)
  def protegida(*args, **kwargs):
    if "usuario_id" not in session:
      flash("Faça login para acessar esta página.", "erro")
      return redirect(url_for("login", next=request.path))
    return rota(*args, **kwargs)
  return protegida
# Rotas
@app.route("/")
def index():
  if ERRO_IMOVEIS:
    flash(ERRO_IMOVEIS, "erro")
  return render_template("index.html", destaques=carregar_destaques(IMOVEIS))

@app.route("/cadastrar_imovel")
def cadastrar_imovel():
  return render_template("publicar.html")

@app.route("/enviar_dados", methods=["POST"])
def enviar_dados():

  foto = request.files.get("usuario_fotos")
  erros = validar_imovel(request.form, foto)
  if erros:
    for erro in erros:
      flash(erro, "erro")
    return redirect(url_for("cadastrar_imovel"))
  
  # O próximo id é o maior id que já existe + 1.
  novo_id = str(max((int(imovel["id"]) for imovel in IMOVEIS), default=0) + 1)

  imovel = {
    "id": novo_id,
    "titulo": request.form.get("anuncio_titulo", "").strip(),
    "tipo": request.form.get("imovel_tipo", "").strip(),
    "bairro": request.form.get("imovel_bairro", "").strip(),
    "cidade": request.form.get("imovel_cidade", "").strip(),
    "preco": request.form.get("anuncio_preco", "").strip(),
    "quartos": request.form.get("imovel_quartos", "").strip(),
    "banheiros": request.form.get("imovel_banheiros", "").strip(),
    "area": request.form.get("imovel_area", "").strip(),
    "imagem": salvar_foto(foto, novo_id),
    "destaque": "nao",
  }

  with trava_csv:
    with open(CSV_IMOVEIS, "a", newline="", encoding="utf-8") as arquivo:
      writer = csv.DictWriter(arquivo, fieldnames=CAMPOS_IMOVEL)
      writer.writerow(imovel)
    # O CSV só é lido quando o app abre, então atualizamos a lista na memória também.
    IMOVEIS.append(imovel)

  flash("Imóvel publicado com sucesso!", "sucesso")
  return redirect(url_for("detalhes_imovel", id_imovel=novo_id))
# login
def validar_login(form):
  """Valida o formato dos campos. Lista vazia = pode tentar autenticar."""
  erros = []

  email = form.get("email", "").strip().lower()
  senha = form.get("senha", "")

  if not email:
    erros.append("Informe seu e-mail.")
  elif not REGEX_EMAIL.match(email) or len(email) > 150:
    erros.append("Informe um e-mail válido.")

  if not senha:
    erros.append("Informe sua senha.")
  elif len(senha) > 128:
    erros.append("Senha inválida.")

  return erros
#autentificação de usuário
def usuario_logado():
  """Devolve o usuário da sessão, ou None."""
  usuario_id = session.get("usuario_id")
  if usuario_id is None:
    return None
  for usuario in carregar_usuarios():
    if str(usuario["id"]) == str(usuario_id):
      return usuario
  session.clear()  # o usuário não existe mais no CSV
  return None

def destino_seguro(url):
  """Só aceita caminhos internos (/algo), nunca endereços de outros sites."""
  if not url:
    return url_for("index")
  partes = urlparse(url)
  if partes.netloc or partes.scheme or not url.startswith("/") or url.startswith("//"):
    return url_for("index")
  return url


@app.context_processor
def injetar_usuario():
  """Deixa `usuario` disponível em todos os templates."""
  return {"usuario": usuario_logado()}

#rota login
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

@app.route("/financiamento")
def financiamento():
  return render_template("financiamento.html")

@app.route("/empreendimentos")
def empreendimentos():
  return render_template("empreendimentos.html")

@app.route("/imoveis")
def listar_imoveis():
  if ERRO_IMOVEIS:
    flash(ERRO_IMOVEIS, "erro")

  imoveis = list(IMOVEIS)
  imoveis = filtrar_imoveis(imoveis, request.args)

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

  return redirect(url_for("obrigado", id_imovel=imovel_id))

@app.route("/obrigado/<id_imovel>")
def obrigado(id_imovel):
  imovel = buscar_imovel(id_imovel)
  if imovel is None:
    abort(404)
  return render_template("obrigado.html", imovel=imovel)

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

# Cadastro de usuário
def limpar(texto):
  """Impede que o Excel execute fórmulas digitadas pelo usuário."""
  texto = texto.strip()
  if texto and texto[0] in "=+-@":
    texto = "'" + texto
  return texto


def carregar_usuarios():
  if not os.path.exists(ARQ_USUARIOS):
    return []
  with open(ARQ_USUARIOS, newline="", encoding="utf-8-sig") as f:
    return list(csv.DictReader(f))


def buscar_usuario_por_email(email):
  email = email.strip().lower()
  for usuario in carregar_usuarios():
    if usuario["email"] == email:
      return usuario
  return None


def salvar_usuario(nome, email, telefone, senha):
  """Grava o usuário no CSV. Retorna o usuário salvo, ou None se o e-mail já existe."""
  email = email.strip().lower()

  with trava_csv:
    usuarios = carregar_usuarios()

    if any(u["email"] == email for u in usuarios):
      return None

    novo_id = max((int(u["id"]) for u in usuarios), default=0) + 1
    usuario = {
      "id": novo_id,
      "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
      "nome": limpar(nome),
      "email": email,
      "telefone": limpar(telefone),
      "senha_hash": generate_password_hash(senha),
    }

    arquivo_novo = not os.path.exists(ARQ_USUARIOS)
    os.makedirs(os.path.dirname(ARQ_USUARIOS), exist_ok=True)
    with open(ARQ_USUARIOS, "a", newline="", encoding="utf-8-sig") as f:
      writer = csv.DictWriter(f, fieldnames=CAMPOS_USUARIO)
      if arquivo_novo:
        writer.writeheader()
      writer.writerow(usuario)

    return usuario
# Validação de usuário
REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_usuario(form):
  """Devolve uma lista de mensagens de erro. Lista vazia = tudo certo."""
  erros = []

  nome = form.get("nome", "").strip()
  email = form.get("email", "").strip().lower()
  telefone = re.sub(r"\D", "", form.get("telefone", ""))  # só os dígitos
  senha = form.get("senha", "")
  confirmar = form.get("confirmar_senha", "")

  # Nome
  if len(nome) < 3:
    erros.append("O nome deve ter pelo menos 3 caracteres.")
  elif len(nome) > 100:
    erros.append("O nome deve ter no máximo 100 caracteres.")
  elif not any(c.isalpha() for c in nome):
    erros.append("O nome deve conter letras.")

  # E-mail
  if not REGEX_EMAIL.match(email):
    erros.append("Informe um e-mail válido (exemplo: nome@email.com).")
  elif len(email) > 150:
    erros.append("O e-mail deve ter no máximo 150 caracteres.")

  # Telefone (opcional): DDD + número = 10 ou 11 dígitos
  if telefone and len(telefone) not in (10, 11):
    erros.append("Informe o telefone com DDD (10 ou 11 números).")

  # Senha
  if len(senha) < 8:
    erros.append("A senha precisa ter no mínimo 8 caracteres.")
  elif len(senha) > 128:
    erros.append("A senha deve ter no máximo 128 caracteres.")
  elif not (any(c.isalpha() for c in senha) and any(c.isdigit() for c in senha)):
    erros.append("A senha deve conter letras e números.")
  elif senha.lower() == email:
    erros.append("A senha não pode ser igual ao e-mail.")

  if senha != confirmar:
    erros.append("As senhas não coincidem.")

  # Termo LGPD
  if not form.get("aceite_lgpd"):
    erros.append("É necessário aceitar o termo de uso dos dados.")

  return erros
#Logout
@app.route("/sair", methods=["POST"])
def sair():
  session.clear()
  flash("Você saiu da sua conta.", "sucesso")
  return redirect(url_for("index"))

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

if __name__ == "__main__":
  app.run(debug=True)
