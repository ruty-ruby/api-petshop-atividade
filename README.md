# API Pet Shop + frontend hotel-pets-2info2

Backend FastAPI com MySQL. As respostas seguem o padrão didático da aula (`dados` e `didatica`) e também mantêm compatibilidade com os nomes de campos usados no frontend Vue.

## Banco de dados

Execute `schema.sql` no MySQL Workbench. Ele cria o banco `petshop_api`, além das tabelas `tutores` e `pets`, ligadas por `pets.tutor_id`.

Configure as variáveis no `.env` local (não publique senhas):

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_NAME=petshop_api
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
```

## Iniciar a API

Na pasta do projeto, crie/ative um ambiente virtual, instale os pacotes do `requirements.txt` e inicie o Uvicorn:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

A documentação Swagger ficará em `http://127.0.0.1:8000/docs`.

## Operações usadas pelo frontend

- `GET /tutores` (`listartutores`)
- `GET /pets` (`listarpets`)
- `GET /tutores/{tutor_id}` (`consultartutor`)
- `GET /pets/{pet_id}` (`consultarpet`)

A API permite CORS para `http://localhost:5173` e `http://127.0.0.1:5173` no desenvolvimento local. Para outros endereços, ajuste a lista `allow_origins` em `main.py`.
