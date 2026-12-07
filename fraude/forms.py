from django import forms

class TransactionForm(forms.Form):
    montant = forms.FloatField(min_value=0.01, initial=1800)
    anciennete = forms.IntegerField(min_value=0, initial=30)
    freq_24h = forms.IntegerField(min_value=0, initial=4)
    nuit = forms.IntegerField(min_value=0, max_value=1, initial=1)