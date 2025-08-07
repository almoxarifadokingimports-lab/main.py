from fastapi import FastAPI, Query
from typing import List
from pydantic import BaseModel
import requests

app = FastAPI(
    title="API de Busca NCM - SISCOMEX",
    description="Busca NCMs vigentes da SISCOMEX por palavra-chave",
    version="1.0.0"
)

# Modelo de resposta baseado na estrutura da base da SISCOMEX
class NCM(BaseModel):
    codigo: str
    descricao: str
    dataInicio: str
    dataFim: str

# URL pública da base NCM
SISCOMEX_URL = "https://portalunico.siscomex.gov.br/classif/api/publico/nomenclatura/download/json"

@app.get("/buscar", response_model=List[NCM])
def buscar_ncm(q: str = Query(..., description="Palavra-chave da descrição do produto")):
    """
    Endpoint para buscar NCMs vigentes da base SISCOMEX.
    Filtra registros que contenham a palavra-chave na descrição e tenham dataFim igual a '9999-12-31'.
    Limita a resposta a 5 itens.
    """
    try:
        # Consulta à base oficial da SISCOMEX
        response = requests.get(SISCOMEX_URL)
        response.raise_for_status()
        dados = response.json().get("nomenclaturas", [])

        # Filtra registros com base na palavra-chave e validade
        resultados = [
            NCM(**item) for item in dados
            if q.lower() in item["descricao"].lower() and item["dataFim"] == "9999-12-31"
        ]

        return resultados[:5]

    except Exception as e:
        # Em caso de erro, retorna a exceção formatada
        return [{"codigo": "erro", "descricao": str(e), "dataInicio": "", "dataFim": ""}]
