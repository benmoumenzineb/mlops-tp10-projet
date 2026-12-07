import logging
import time
import uuid
import os
import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from dotenv import load_dotenv

# Charger les variables du fichier .env
load_dotenv()

VERSION_MODELE = "1.0.0"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("fraude-api")

modele = joblib.load("models/model.pkl")

app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)

# --- Configuration CORS ---
origines_web = os.getenv("ORIGINES_WEB", "").split(",")
journal.info(f"CORS origines autorisees : {origines_web}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origines_web if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# --------------------------

class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    montant: float = Field(gt=0, le=1_000_000)
    anciennete: int = Field(ge=0, le=600)
    freq_24h: int = Field(ge=0, le=500)
    nuit: int = Field(ge=0, le=1)

class Prediction(BaseModel):
    fraude: bool
    probabilite: float
    version_modele: str
    id_requete: str

@app.get("/health")
def health():
    return {"statut": "ok", "modele_charge": modele is not None}

@app.get("/v1/model-info")
def model_info():
    return {"version_modele": VERSION_MODELE, "variables": list(modele.feature_names_in_)}

@app.post("/v1/predict", response_model=Prediction)
def predict(t: Transaction):
    debut = time.perf_counter()
    X = pd.DataFrame([t.model_dump()])
    p = float(modele.predict_proba(X)[0, 1])
    rid = uuid.uuid4().hex[:8]
    duree = (time.perf_counter() - debut) * 1000
    journal.info("prediction id=%s version=%s proba=%4f duree_ms=%1f", rid, VERSION_MODELE, p, duree)
    return Prediction(fraude=p > 0.5, probabilite=round(p, 4), version_modele=VERSION_MODELE, id_requete=rid)