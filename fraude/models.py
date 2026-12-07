from django.db import models

class Prediction(models.Model):
    montant = models.FloatField()
    anciennete = models.IntegerField()
    freq_24h = models.IntegerField()
    nuit = models.IntegerField()
    probabilite = models.FloatField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.montant} MAD -> Proba: {self.probabilite}"