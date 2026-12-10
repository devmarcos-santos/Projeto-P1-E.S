# Projeto-P1-E.S — Imobiliária P1

Aplicação web de uma imobiliária, desenvolvida no projeto interdisciplinar do 1º período de Engenharia de Software (Programação Web 1, Introdução à Programação e Introdução à Engenharia de Software — 2026.2).

## Funcionalidades

- Página inicial com imóveis em destaque
- Listagem de imóveis com filtros (tipo, quartos, banheiros) e ordenação por preço
- Página de detalhes do imóvel, com tabela de características
- Contato com o anunciante (mensagem salva em CSV)
- Cadastro de usuário, login e logout (senha guardada com hash)
- Publicação de imóvel com foto (somente para usuários logados)
- Páginas de financiamento e empreendimentos

## Tecnologias

- Python 3 e Flask
- HTML5, CSS3 e templates Jinja2 (todas as páginas herdam de `base.html`)
- Persistência em arquivos CSV
- Git, GitHub e GitHub Projects

## Como executar

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
python app.py
```

Depois, acesse http://127.0.0.1:5000 no navegador.

## Estrutura

O projeto segue o padrão MVC, como no diagrama de arquitetura:

```
projeto/
├── app.py                  # cria o app Flask, configura a sessão e registra as rotas
├── rotas/                  # Controller: recebem as requisições e devolvem as páginas
│   ├── paginas.py          #   início, financiamento, empreendimentos e páginas de erro
│   ├── imoveis.py          #   listagem, detalhes e publicação de imóveis
│   ├── usuarios.py         #   cadastro, login e logout
│   └── contatos.py         #   contato com o anunciante
├── modelos/                # Model: regras e leitura/gravação dos CSVs
│   ├── arquivos.py         #   caminhos dos arquivos de dados
│   ├── imoveis.py          #   gestão de imóveis
│   ├── buscas.py           #   gestão de buscas (filtros e ordenação)
│   ├── imagens.py          #   gestão de imagens (fotos dos imóveis)
│   ├── usuarios.py         #   gestão de usuários
│   ├── autenticacao.py     #   gestão de autenticação (login e sessão)
│   └── contatos.py         #   gestão de contatos
├── templates/              # View: páginas HTML (Jinja2)
├── static/                 # View: CSS e imagens
├── data/
│   └── imoveis.csv         # imóveis (lido quando a aplicação inicia)
├── diagramas/              # diagramas de casos de uso e de arquitetura
├── requirements.txt
└── README.md
```

Os arquivos `data/usuarios.csv` e `data/contatos.csv` são criados automaticamente quando o primeiro usuário se cadastra ou a primeira mensagem é enviada.

## Diagramas

### Casos de uso

![Diagrama de casos de uso](diagramas/casos-de-uso.drawio.svg)

Arquivo do draw.io: [diagramas/casos-de-uso.drawio.svg](diagramas/casos-de-uso.drawio.svg). O GitHub mostra o arquivo como imagem, e ele abre para edição no [app.diagrams.net](https://app.diagrams.net) (*Arquivo → Abrir*).

### Arquitetura (cliente, servidor Flask e armazenamento CSV)

![Diagrama de arquitetura](diagramas/arquitetura.png)

Arquivo editável: [diagramas/arquitetura.svg](diagramas/arquitetura.svg)

## Gestão do projeto

- Board: [Projeto P1 E.S](https://github.com/users/devmarcos-santos/projects/1)
- Fluxo de branches: `main` (estável), `develop` (integração) e `feature/nome-da-feature`
- Commits no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/)

## Créditos das imagens

As fotos dos imóveis de exemplo são do [Unsplash](https://unsplash.com) e usadas sob a [Licença Unsplash](https://unsplash.com/license).
