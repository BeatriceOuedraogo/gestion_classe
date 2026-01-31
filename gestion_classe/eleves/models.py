from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Etablissement(models.Model):
    nom = models.CharField(max_length=200)
    adresse = models.TextField()
    
    class Meta:
        verbose_name_plural = "Etablissements"
    
    def __str__(self):
        return self.nom


class Classe(models.Model):
    NIVEAUX = [
        ('CP1', 'CP1'),
        ('CP2', 'CP2'),
        ('CE1', 'CE1'),
        ('CE2', 'CE2'),
        ('CM1', 'CM1'),
        ('CM2', 'CM2'),
        ('6eme', '6ème'),
        ('5eme', '5ème'),
        ('4eme', '4ème'),
        ('3eme', '3ème'),
        ('2nde', 'Seconde'),
        ('1ere', 'Première'),
        ('Tle', 'Terminale'),
    ]
    
    etablissement = models.ForeignKey(Etablissement, on_delete=models.CASCADE, related_name='classes')
    nom = models.CharField(max_length=100)
    niveau = models.CharField(max_length=10, choices=NIVEAUX)
    capacite_max = models.IntegerField(validators=[MinValueValidator(1)])
    annee_scolaire = models.CharField(max_length=9, help_text="Ex: 2024-2025")
    
    class Meta:
        verbose_name_plural = "Classes"
        unique_together = ['nom', 'annee_scolaire']
    
    def __str__(self):
        return f"{self.nom} - {self.niveau} ({self.annee_scolaire})"
    
    def get_effectif(self):
        return self.eleves.count()


class Eleve(models.Model):
    classe = models.ForeignKey(Classe, on_delete=models.SET_NULL, null=True, blank=True, related_name='eleves')
    matricule = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    adresse = models.TextField()
    date_inscription = models.DateField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Elèves"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"


class Parent(models.Model):
    LIEN_PARENTE = [
        ('pere', 'Père'),
        ('mere', 'Mère'),
        ('tuteur', 'Tuteur'),
        ('autre', 'Autre'),
    ]
    
    eleves = models.ManyToManyField(Eleve, related_name='parents')
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    lien = models.CharField(max_length=10, choices=LIEN_PARENTE)
    telephone = models.CharField(max_length=20)
    email = models.EmailField()
    
    class Meta:
        verbose_name_plural = "Parents"
    
    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_lien_display()})"


class Professeur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    specialite = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20)
    classes = models.ManyToManyField(Classe, related_name='professeurs', blank=True)
    
    class Meta:
        verbose_name_plural = "Professeurs"
    
    def __str__(self):
        return f"{self.nom} {self.prenom} - {self.specialite}"


class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    coefficient = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    heures_hebdo = models.IntegerField(validators=[MinValueValidator(1)])
    classes = models.ManyToManyField(Classe, related_name='matieres')
    professeur = models.ForeignKey(Professeur, on_delete=models.SET_NULL, null=True, related_name='matieres')
    
    class Meta:
        verbose_name_plural = "Matières"
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class Emploi(models.Model):
    JOURS = [
        ('lundi', 'Lundi'),
        ('mardi', 'Mardi'),
        ('mercredi', 'Mercredi'),
        ('jeudi', 'Jeudi'),
        ('vendredi', 'Vendredi'),
        ('samedi', 'Samedi'),
    ]
    
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='emplois')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='emplois')
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='emplois')
    jour_semaine = models.CharField(max_length=10, choices=JOURS)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    salle = models.CharField(max_length=50)
    
    class Meta:
        verbose_name = "Emploi du temps"
        verbose_name_plural = "Emplois du temps"
        ordering = ['jour_semaine', 'heure_debut']
    
    def __str__(self):
        return f"{self.classe} - {self.matiere} - {self.get_jour_semaine_display()} {self.heure_debut}"


class Note(models.Model):
    TYPE_EVALUATION = [
        ('devoir', 'Devoir'),
        ('composition', 'Composition'),
        ('interrogation', 'Interrogation'),
        ('tp', 'Travaux Pratiques'),
    ]

    TRIMESTRE_CHOICES = [
        ('1', 'Premier Trimestre'),
        ('2', 'Deuxième Trimestre'),
        ('3', 'Troisième Trimestre'),
    ]
    
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='notes')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='notes')
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='notes')
    valeur = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(20)])
    type_evaluation = models.CharField(max_length=20, choices=TYPE_EVALUATION)
    date_evaluation = models.DateField()
    trimestre = models.CharField(max_length=1, choices=TRIMESTRE_CHOICES, default='1')
    commentaire = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Notes"
        ordering = ['-date_evaluation']
    
    def __str__(self):
        return f"{self.eleve} - {self.matiere} : {self.valeur}/20"