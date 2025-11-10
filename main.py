from fastapi import FastAPI, HTTPException
from pyairtable import Table
import os

app = FastAPI()

AIRTABLE_API_KEY = os.environ["AIRTABLE_API_KEY"]
AIRTABLE_BASE_ID = os.environ["AIRTABLE_BASE_ID"]

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/recommendations")
def recommendations(submission_id: str):
    tally = Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, "Tally")
    dishes = Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, "Dishes")

    record = tally.first(formula=f"{{Submission ID}} = '{submission_id}'")
    if not record:
        raise HTTPException(status_code=404, detail="Submission non trouvée")

    fields = record["fields"]
    culture = fields.get("Par quel(s) type(s) de cuisine seriez-vous intéressé?")
    prestation = fields.get("Quelle offre souhaitez-vous ?")

    results = []
    for dish in dishes.all():
        f = dish["fields"]
        if f.get("Cuisine") == culture and prestation in (f.get("Prestations") or ""):
            results.append({
                "nom": f.get("Nom du plat"),
                "prix": f.get("Prix HT par portion (€)"),
                "type": f.get("Type"),
                "cuisine": f.get("Cuisine")
            })

    return {"count": len(results[:10]), "results": results[:10]}
