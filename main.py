import logging
from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from pydantic import BaseModel

from database import executar_sql

app = FastAPI(title="API Pet Shop — Desenvolvimento Web II")

# Vue/Vite local addresses. Credentials are unnecessary for this API, so avoid
# wildcard origins combined with credentialed CORS requests.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class EnderecoIn(BaseModel):
    rua: Optional[str] = None
    numero: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None


class TutorIn(BaseModel):
    nome: str
    telefone: str
    cpf_cnpj: Optional[str] = None
    email: Optional[str] = None
    data_nascimento: Optional[str] = None
    data: Optional[str] = None
    endereco: Optional[EnderecoIn] = None


class PetIn(BaseModel):
    nome: str
    especie: str
    tutor_id: Optional[int] = None
    tutorId: Optional[int] = None


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def formatar_data_nascimento(valor):
    if valor is None or valor == "":
        return None
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, str):
        try:
            return date.fromisoformat(valor).isoformat()
        except ValueError:
            return valor
    return valor


def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "cpf_cnpj": tutor["cpf_cnpj"],
        "email": tutor["email"],
        "data_nascimento": formatar_data_nascimento(tutor["data_nascimento"]),
        "data": formatar_data_nascimento(tutor["data_nascimento"]),
        "endereco": {
            "rua": tutor["rua"],
            "numero": tutor["numero"],
            "bairro": tutor["bairro"],
            "cidade": tutor["cidade"],
            "estado": tutor["estado"],
            "cep": tutor["cep"],
        },
    }


def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "tutor_id": pet["tutor_id"],
        # Alias compatible with the original Vue + JSON Server frontend.
        "tutorId": pet["tutor_id"],
    }


@app.get("/tutores", operation_id="listartutores")
def listar_tutores():
    sql = """
        SELECT id, nome, telefone, cpf_cnpj, email, data_nascimento,
               rua, numero, bairro, cidade, estado, cep
        FROM tutores
        ORDER BY id
    """
    tutores = executar_sql(sql)
    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "didatica": {"sql": sql.strip(), "parametros": []},
    }


@app.get("/tutores/{tutor_id}", operation_id="consultartutor")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = """
        SELECT id, nome, telefone, cpf_cnpj, email, data_nascimento,
               rua, numero, bairro, cidade, estado, cep
        FROM tutores
        WHERE id = %s
    """
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)
    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return {
        "dados": representar_tutor(tutores[0]),
        "didatica": {"sql": sql.strip(), "parametros": list(parametros)},
    }


@app.post("/tutores", status_code=201)
def criar_tutor(tutor: TutorIn):
    endereco = tutor.endereco or EnderecoIn()
    data_nascimento = formatar_data_nascimento(tutor.data_nascimento or tutor.data)
    sql = """
        INSERT INTO tutores (
            nome, telefone, cpf_cnpj, email, data_nascimento,
            rua, numero, bairro, cidade, estado, cep
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    parametros = (
        tutor.nome,
        tutor.telefone,
        tutor.cpf_cnpj,
        tutor.email,
        data_nascimento,
        endereco.rua,
        endereco.numero,
        endereco.bairro,
        endereco.cidade,
        endereco.estado,
        endereco.cep,
    )
    resultado = executar_sql(sql, parametros, commit=True)
    novo_tutor = {
        "id": resultado["lastrowid"],
        "nome": tutor.nome,
        "telefone": tutor.telefone,
        "cpf_cnpj": tutor.cpf_cnpj,
        "email": tutor.email,
        "data_nascimento": data_nascimento,
        "data": data_nascimento,
        "endereco": endereco.model_dump(),
    }
    return {
        "dados": novo_tutor,
        "didatica": {"sql": sql.strip(), "parametros": list(parametros)},
    }


@app.delete("/tutores/{tutor_id}")
def excluir_tutor(tutor_id: int = Path(gt=0)):
    resultado = executar_sql("DELETE FROM tutores WHERE id = %s", (tutor_id,), commit=True)
    if resultado["rowcount"] == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return {"dados": {"id": tutor_id, "removido": True}}


@app.get("/pets", operation_id="listarpets")
def listar_pets():
    sql = "SELECT id, nome, especie, tutor_id FROM pets ORDER BY id"
    pets = executar_sql(sql)
    return {
        "dados": [representar_pet(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }


@app.get("/pets/{pet_id}", operation_id="consultarpet")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie, tutor_id FROM pets WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)
    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return {
        "dados": representar_pet(pets[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/pets", status_code=201)
def criar_pet(pet: PetIn):
    tutor_id = pet.tutor_id if pet.tutor_id is not None else pet.tutorId
    if not tutor_id:
        raise HTTPException(status_code=400, detail="tutor_id é obrigatório")
    tutores = executar_sql("SELECT id FROM tutores WHERE id = %s", (tutor_id,))
    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    sql = "INSERT INTO pets (nome, especie, tutor_id) VALUES (%s, %s, %s)"
    parametros = (pet.nome, pet.especie, tutor_id)
    resultado = executar_sql(sql, parametros, commit=True)
    novo_pet = {
        "id": resultado["lastrowid"],
        "nome": pet.nome,
        "especie": pet.especie,
        "tutor_id": tutor_id,
        "tutorId": tutor_id,
    }
    return {
        "dados": novo_pet,
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.delete("/pets/{pet_id}")
def excluir_pet(pet_id: int = Path(gt=0)):
    resultado = executar_sql("DELETE FROM pets WHERE id = %s", (pet_id,), commit=True)
    if resultado["rowcount"] == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return {"dados": {"id": pet_id, "removido": True}}
