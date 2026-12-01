# Sistema de Doação de Sangue

Projeto desenvolvido para a disciplina Projeto de Extensão em Software Fullstack.

## 1. Problema

Hemocentros e bancos de sangue enfrentam dois problemas recorrentes:

1. Falta de agendamento organizado. Doadores comparecem sem horário marcado, o que gera filas e desperdício de tempo para o doador e para a equipe.
2. Falta de visibilidade do estoque. A equipe nem sempre sabe, em tempo real, quais tipos sanguíneos estão em falta, o que dificulta campanhas direcionadas.

O sistema permite que doadores se cadastrem e agendem doações pela internet. A equipe do hemocentro, por sua vez, gerencia os agendamentos e o estoque de cada tipo sanguíneo em um painel próprio.

## 2. Arquitetura

O sistema é dividido em três camadas: front-end, back-end e banco de dados.

```
Doacerto-api/
├── backend/            API em Python (FastAPI)
│   ├── main.py         rotas da API
│   ├── models.py       tabelas do banco (SQLAlchemy)
│   ├── schemas.py      validação dos dados (Pydantic)
│   ├── auth.py         senha criptografada e token JWT
│   ├── database.py     conexão com o banco
│   └── requirements.txt
├── frontend/           interface web (HTML, CSS e JavaScript)
│   ├── index.html      login e cadastro
│   ├── dashboard.html  painel do doador
│   ├── admin.html      painel do administrador
│   ├── css/
│   └── js/
└── README.md
```

- Front-end: HTML, CSS e JavaScript, que consome a API por meio de requisições `fetch`.
- Back-end: Python com FastAPI, autenticação por token JWT e senhas protegidas com bcrypt.
- Banco de dados: SQLite, no arquivo `doacao_sangue.db`, criado automaticamente na primeira execução e acessado com SQLAlchemy.

## 3. Funcionalidades

Doador:
- cadastro e login;
- visualização do próprio perfil e tipo sanguíneo;
- agendamento de doações, com data, horário e local;
- histórico dos próprios agendamentos;
- consulta ao estoque do hemocentro.

Administrador:
- login com o perfil `admin`;
- listagem de todos os agendamentos, com filtro por status;
- conclusão ou cancelamento de agendamentos;
- gestão do estoque por tipo sanguíneo, com destaque para os tipos abaixo do mínimo.

Ao concluir um agendamento, o sistema registra a data da última doação do doador e soma uma unidade ao estoque do tipo sanguíneo dele. Ao cancelar, o estoque não é alterado.

Na primeira execução é criada uma conta de administrador para testes:

- e-mail: `admin@hemocentro.com`
- senha: `admin123`

## 4. Como executar

Requisito: Python 3.11 ou 3.12 (testado na versão 3.11).

### Back-end

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux ou macOS
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

A API fica disponível em `http://localhost:8000`. A documentação gerada automaticamente (Swagger) fica em `http://localhost:8000/docs`.

### Front-end

Com a API em execução, abra o arquivo `frontend/index.html` no navegador. Se preferir servir os arquivos por HTTP, rode em outro terminal:

```bash
cd frontend
python -m http.server 5500
```

e acesse `http://localhost:5500`.

O front-end consome a API em `http://localhost:8000`, portanto o back-end precisa estar em execução.

## 5. Possíveis melhorias

- impedir o agendamento em datas que já passaram;
- impedir que uma doação já concluída seja concluída novamente;
- exigir um tamanho mínimo de senha no cadastro.
