from django import forms
from .models import Eleve, Classe, Note, Professeur, Matiere, Emploi, Parent


class EleveForm(forms.ModelForm):
    class Meta:
        model = Eleve
        fields = ['matricule', 'nom', 'prenom', 'date_naissance', 'classe', 'adresse']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
        }


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['eleve', 'matiere', 'professeur', 'valeur', 'type_evaluation', 'date_evaluation', 'commentaire']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'valeur': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.25', 'min': '0', 'max': '20'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),
            'professeur': forms.Select(attrs={'class': 'form-control'}),
            'type_evaluation': forms.Select(attrs={'class': 'form-control'}),
        }


class EmploiForm(forms.ModelForm):
    class Meta:
        model = Emploi
        fields = ['classe', 'matiere', 'professeur', 'jour_semaine', 'heure_debut', 'heure_fin', 'salle']
        widgets = {
            'heure_debut': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'salle': forms.TextInput(attrs={'class': 'form-control'}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),
            'professeur': forms.Select(attrs={'class': 'form-control'}),
            'jour_semaine': forms.Select(attrs={'class': 'form-control'}),
        }

class ClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ['etablissement', 'nom', 'niveau', 'capacite_max', 'annee_scolaire']
        widgets = {
            'etablissement': forms.Select(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 6ème A'}),
            'niveau': forms.Select(attrs={'class': 'form-control'}),
            'capacite_max': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'annee_scolaire': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2024-2025'}),
        }

class EleveForm(forms.ModelForm):
    class Meta:
        model = Eleve
        fields = ['matricule', 'nom', 'prenom', 'date_naissance', 'classe', 'adresse']
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2024-001'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ProfesseurForm(forms.ModelForm):
    
        model = Professeur
        fields = ['nom', 'prenom', 'specialite', 'email', 'telephone']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'specialite': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Mathématiques'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
        }




class RechercheEleveForm(forms.Form):
    nom = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}))
    classe = forms.ModelChoiceField(queryset=Classe.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-control'}))
    niveau = forms.ChoiceField(choices=[('', 'Tous les niveaux')] + Classe.NIVEAUX, required=False, widget=forms.Select(attrs={'class': 'form-control'}))

