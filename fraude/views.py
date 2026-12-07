import requests
from django.shortcuts import render
from .forms import TransactionForm
from .models import Prediction

def index(request):
    resultat = None
    erreur = None

    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            donnees = form.cleaned_data
            try:
                # Appel de l'API FastAPI
                r = requests.post('http://localhost:8000/v1/predict', json=donnees)
                r.raise_for_status()
                resultat = r.json()

                # Sauvegarde de l'historique en base
                Prediction.objects.create(
                    montant=donnees['montant'],
                    anciennete=donnees['anciennete'],
                    freq_24h=donnees['freq_24h'],
                    nuit=donnees['nuit'],
                    probabilite=resultat['probabilite']
                )
            except Exception as e:
                erreur = f"Erreur de connexion a l'API : {str(e)}"
    else:
        form = TransactionForm()

    # Récupérer les 10 dernières prédictions
    historique = Prediction.objects.all().order_by('-date_creation')[:10]

    return render(request, 'fraude/index.html', {
        'form': form, 
        'resultat': resultat, 
        'erreur': erreur,
        'historique': historique
    })