from django.urls import path
from . import views

urlpatterns = [
                    # AUTHENTIFICATION 
    path('connexion/',views.connexion, name='connexion'),
    path('deconnection/',views.deconnexion, name='deconnexion'),
                    # PAGE D'ACCUEIL 
    path('', views.dashboard, name='dashboard'),
                    # ÉLÈVES
    path('eleves/', views.liste_eleves, name='liste_eleves'),
    path('eleves/<int:pk>/', views.detail_eleve, name='detail_eleve'),
    path('eleves/<int:pk>/bulletin/<str:trimestre>/', views.bulletin_trimestre, name='bulletin_trimestre'),
    path('eleves/<int:pk>/modifier/', views.modifier_eleve, name='modifier_eleve'),
    path('eleves/<int:pk>/supprimer/', views.supprimer_eleve, name='supprimer_eleve'),
    path('creer/', views.creer_eleve, name='creer_eleve'),
                    # Classes
    path('classes/', views.liste_classes, name='liste_classes'),
    path('classes/creer/', views.creer_classe, name='creer_classe'),
    path('classes/<int:pk>/', views.detail_classe, name='detail_classe'),
    path('classes/<int:pk>/modifier/', views.modifier_classe, name='modifier_classe'),
    path('classes/<int:pk>/supprimer/', views.supprimer_classe, name='supprimer_classe'),
                    # Notes
    path('notes/', views.liste_notes, name='liste_notes'),
    path('notes/ajouter/', views.ajouter_note, name='ajouter_note'),
    path('notes/ajouter/<int:eleve_id>/', views.ajouter_note, name='ajouter_note_eleve'),
    path('notes/<int:pk>/modifier/', views.modifier_note, name='modifier_note'),
    path('notes/<int:pk>/supprimer/', views.supprimer_note, name='supprimer_note'),
    
]