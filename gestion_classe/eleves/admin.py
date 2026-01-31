# eleves/admin.py

from django.contrib import admin
from .models import Etablissement, Classe, Eleve, Parent, Professeur, Matiere, Emploi, Note


@admin.register(Etablissement)
class EtablissementAdmin(admin.ModelAdmin):
    list_display = ('nom', 'adresse')
    search_fields = ('nom',)


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'annee_scolaire', 'etablissement', 'capacite_max', 'effectif_actuel')
    list_filter = ('niveau', 'annee_scolaire', 'etablissement')
    search_fields = ('nom', 'niveau')
    
    def effectif_actuel(self, obj):
        return obj.get_effectif()
    effectif_actuel.short_description = 'Effectif'


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'date_naissance', 'classe', 'date_inscription')
    list_filter = ('classe', 'date_inscription')
    search_fields = ('nom', 'prenom', 'matricule')
    readonly_fields = ('date_inscription',)


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'lien', 'telephone', 'email')
    list_filter = ('lien',)
    search_fields = ('nom', 'prenom', 'email', 'telephone')
    filter_horizontal = ('eleves',)


@admin.register(Professeur)
class ProfesseurAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'specialite', 'email', 'telephone')
    list_filter = ('specialite',)
    search_fields = ('nom', 'prenom', 'email', 'specialite')
    filter_horizontal = ('classes',)


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ('nom', 'code', 'coefficient', 'heures_hebdo', 'professeur')
    list_filter = ('coefficient', 'professeur')
    search_fields = ('nom', 'code')
    filter_horizontal = ('classes',)


@admin.register(Emploi)
class EmploiAdmin(admin.ModelAdmin):
    list_display = ('classe', 'matiere', 'professeur', 'jour_semaine', 'heure_debut', 'heure_fin', 'salle')
    list_filter = ('jour_semaine', 'classe', 'matiere', 'professeur')
    search_fields = ('classe__nom', 'matiere__nom', 'professeur__nom', 'salle')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('eleve', 'matiere', 'valeur', 'type_evaluation', 'date_evaluation', 'professeur','trimestre')
    list_filter = ('type_evaluation', 'date_evaluation', 'matiere','trimestre')
    search_fields = ('eleve__nom', 'eleve__prenom', 'matiere__nom')
    date_hierarchy = 'date_evaluation'


# Personnalisation du site admin
admin.site.site_header = "Administration - Gestion des Classes"
admin.site.site_title = "Gestion Scolaire"
admin.site.index_title = "Tableau de bord"