import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

# On charge le modèle une seule fois au démarrage
modele = joblib.load("model.pkl")

@app.route("/", methods=["GET", "POST"])
def index():
    resultat = None
    erreur = None

    if request.method == "POST":
        try:
            # Récupération des données du formulaire
            montant = float(request.form["montant"])
            anciennete = int(request.form["anciennete"])
            freq_24h = int(request.form["freq_24h"])
            nuit = int(request.form["nuit"])

            # Vérification basique (le TP demande pourquoi il faut vérifier)
            if montant <= 0 or anciennete < 0 or freq_24h < 0 or nuit not in [0, 1]:
                erreur = "Données invalides (valeurs négatives ou nuit différente de 0/1)"
            else:
                # Création du dataframe pour la prédiction
                X = pd.DataFrame([{
                    "montant": montant,
                    "anciennete": anciennete,
                    "freq_24h": freq_24h,
                    "nuit": nuit
                }])
                
                # Prédiction
                p = float(modele.predict_proba(X)[0, 1])
                resultat = {
                    "fraude": p > 0.5,
                    "probabilite": round(p, 4)
                }
        except Exception as e:
            erreur = f"Erreur de format : {str(e)}"

    return render_template("index.html", resultat=resultat, erreur=erreur)

if __name__ == "__main__":
    app.run(port=5001, debug=True)