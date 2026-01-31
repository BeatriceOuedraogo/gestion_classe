from django.shortcuts import render, get_object_or_404
from django.db.models import Avg
from .models import Eleve, Classe, Note, Professeur, Matiere, Emploi, Parent, Etablissement
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import EleveForm, ClasseForm, ProfesseurForm, NoteForm, EmploiForm
from django.contrib import messages


# ========== Vue de connexion ==========
def connexion(request):
    """Page de connexion"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Rediriger vers la page demandée ou le dashboard
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
            
        else:
            error_message = "Nom d'utilisateur ou mot de passe incorrect."
            return render(request, 'gestion/connexion.html', {'error': error_message})
    
    return render(request, 'gestion/connexion.html')
        
def deconnexion(request):
    """Déconnexion de l'utilisateur"""
    logout(request)
    return redirect('connexion')


# Dashboard 
@login_required #exige que l'utilisateur soit connecter
def dashboard(request):
    "Page d'accueil "
    context = {
        'total_eleves': Eleve.objects.count(),
        'total_classes': Classe.objects.count(),
        'total_professeurs': Professeur.objects.count(),
        'total_matieres': Matiere.objects.count(),
    }
    return render(request, 'gestion/dashboard.html', context)


#  Liste des élèves 
@login_required 
def liste_eleves(request):
    "Afficher tous les élèves"
    eleves = Eleve.objects.select_related('classe').all().order_by('nom', 'prenom')
    return render(request, 'gestion/eleves/liste.html', {'eleves': eleves})
    
    # Détail d'un élève avec moyennes par trimestre 
@login_required    
def detail_eleve(request, pk):
    "Afficher les informations et notes élève par trimestre"
    eleve = get_object_or_404(Eleve, pk=pk)
    

    # Préparer les données pour chaque trimestre
    bulletins = {}
    for trimestre_num in ['1', '2', '3']:
        notes_trimestre = Note.objects.filter(
            eleve=eleve, 
            trimestre=trimestre_num
        ).select_related('matiere', 'professeur').order_by('matiere__nom')
        if notes_trimestre.exists():
            # Grouper les notes par matière
            notes_par_matiere = {}
            for note in notes_trimestre:
                if note.matiere not in notes_par_matiere:
                    notes_par_matiere[note.matiere] = []
                notes_par_matiere[note.matiere].append(note)
                # Calculer la moyenne par matière
            moyennes_matieres = []
            total_points = 0
            total_coefs = 0
            for matiere, notes in notes_par_matiere.items():
                moy_mat = sum(note.valeur for note in notes) / len(notes)
                # On prend le commentaire de la dernière note saisie
                obs = notes[-1].commentaire if notes[-1].commentaire else ""
                moyennes_matieres.append({
                    'matiere': matiere,
                    'notes': notes,
                    'moyenne': round(moy_mat, 2),
                    'coefficient': matiere.coefficient,
                    'observation':obs,#passe a l'observation
                })
                total_points += moy_mat * matiere.coefficient
                total_coefs += matiere.coefficient

            bulletins[trimestre_num] = {
                'moyennes_matieres': moyennes_matieres,
                'moyenne_generale': round(total_points / total_coefs, 2) if total_coefs > 0 else 0,
            }
        context = {
        'eleve': eleve,
        'bulletins': bulletins,
        'parents': eleve.parents.all(),
    }
    return render(request, 'gestion/eleves/detail.html', context)

#  Bulletin d'un trimestre
@login_required 
def bulletin_trimestre(request, pk, trimestre):
    eleve = get_object_or_404(Eleve, pk=pk)
    
    # 1. Conversion sécurisée du trimestre
    try:
        trimestre_int = int(trimestre)
    except ValueError:
        trimestre_int = 1
    
    # 2. Récupération des notes (Assurez-vous que le champ s'appelle 'trimestre' en base)
    notes_trimestre = Note.objects.filter(
        eleve=eleve, 
        trimestre=trimestre_int
    ).select_related('matiere').order_by('matiere__nom')
    
    # 3. Grouper les notes par matière
    notes_par_matiere = {}
    for note in notes_trimestre:
        if note.matiere not in notes_par_matiere:
            notes_par_matiere[note.matiere] = []
        notes_par_matiere[note.matiere].append(note)
    
    # 4. Calcul des résultats par matière
    resultats = []
    total_points = 0
    total_coefs = 0

    for matiere, notes in notes_par_matiere.items():
        moyenne_matiere = sum(n.valeur for n in notes) / len(notes)
        points_matiere = moyenne_matiere * matiere.coefficient
        
        resultats.append({
            'matiere': matiere.nom,
            'coefficient': matiere.coefficient,
            'notes': [n.valeur for n in notes],
            'moyenne': round(moyenne_matiere, 2),
            'points': round(points_matiere, 2),
        })
        total_points += points_matiere
        total_coefs += matiere.coefficient

    # 5. Moyenne générale et appréciation
    moyenne_generale = round(total_points / total_coefs, 2) if total_coefs > 0 else 0
    
    if moyenne_generale >= 16: appreciation = "Très bien"
    elif moyenne_generale >= 14: appreciation = "Bien"
    elif moyenne_generale >= 12: appreciation = "Assez bien"
    elif moyenne_generale >= 10: appreciation = "Passable"
    else: appreciation = "Insuffisant"

    # 6. Construction du contexte final
    context = {
        'eleve': eleve,
        'trimestre_display': dict(Note.TRIMESTRE_CHOICES).get(trimestre_int, "Trimestre Inconnu"),
        'resultats': resultats,
        'moyenne_generale': moyenne_generale,
        'total_points': round(total_points, 2),
        'total_coefs': total_coefs,
        'appreciation': appreciation,
        'classe': eleve.classe,
        'annee_scolaire': eleve.classe.annee_scolaire if eleve.classe else "N/A",
    }

    return render(request, 'gestion/eleves/bulletin.html', context)


# Liste des classes
@login_required 
def liste_classes(request):
    "Afficher toutes les classes"
    classes = Classe.objects.select_related('etablissement').all()
    return render(request, 'gestion/classes/liste.html', {'classes': classes})

# Détail d'une classe
@login_required
def detail_classe(request, pk):
    "Afficher les informations d'une classe"
    classe = get_object_or_404(Classe, pk=pk)
    eleves = classe.eleves.all().order_by('nom', 'prenom')
    context = {
        'classe': classe,
        'eleves': eleves,
        'professeurs': classe.professeurs.all(),
        'matieres': classe.matieres.all(),
    }
    return render(request, 'gestion/classes/detail.html', context)

# Liste des notes
 
def liste_notes(request):
    "Afficher toutes les notes avec filtre par trimestre"
    notes = Note.objects.select_related(
        'eleve', 'matiere', 'professeur', 'eleve__classe'
    ).all().order_by('-date_evaluation')

    # Filtre par trimestre si spécifié
    trimestre_filtre = request.GET.get('trimestre')
    if trimestre_filtre:
        notes = notes.filter(trimestre=trimestre_filtre)
    
    context = {
        'notes': notes,
        'matieres': Matiere.objects.all(),
        'classes': Classe.objects.all(),
        'trimestres': Note.TRIMESTRE_CHOICES,
        'trimestre_filtre': trimestre_filtre,
    }
    return render(request, 'gestion/notes/liste.html', context)

# ========== GESTION DES ÉLÈVES ==========

@login_required
def creer_eleve(request):
    """Créer un nouvel élève"""
    if request.method == 'POST':
        form = EleveForm(request.POST)
        if form.is_valid():
            eleve = form.save()
            messages.success(request, f'L\'élève {eleve.nom} {eleve.prenom} a été créé avec succès.')
            return redirect('detail_eleve', pk=eleve.pk)
    else:
        form = EleveForm()
    
    return render(request, 'gestion/eleves/form.html', {
        'form': form,
        'title': 'Créer un élève',
        'button_text': 'Créer'
    })
@login_required
def modifier_eleve(request, pk):
    """Modifier un élève existant"""
    eleve = get_object_or_404(Eleve, pk=pk)
    
    if request.method == 'POST':
        form = EleveForm(request.POST, instance=eleve)
        if form.is_valid():
            form.save()
            messages.success(request, f'L\'élève {eleve.nom} {eleve.prenom} a été modifié avec succès.')
            return redirect('detail_eleve', pk=eleve.pk)
    else:
        form = EleveForm(instance=eleve)
    
    return render(request, 'gestion/eleves/form.html', {
        'form': form,
        'title': 'Modifier l\'élève',
        'button_text': 'Modifier',
        'eleve': eleve
    })
@login_required
def supprimer_eleve(request, pk):
    """Supprimer un élève"""
    eleve = get_object_or_404(Eleve, pk=pk)
    
    if request.method == 'POST':
        nom = f'{eleve.nom} {eleve.prenom}'
        eleve.delete()
        messages.success(request, f'L\'élève {nom} a été supprimé.')
        return redirect('liste_eleves')
    
    return render(request, 'gestion/eleves/confirmer_suppression.html', {'eleve': eleve})

# ========== GESTION DES CLASSES ==========

@login_required
def creer_classe(request):
    """Créer une nouvelle classe"""
    if request.method == 'POST':
        form = ClasseForm(request.POST)
        if form.is_valid():
            classe = form.save()
            messages.success(request, f'La classe {classe.nom} a été créée avec succès.')
            return redirect('liste_classes')
        else:
            print("❌ ERREURS FORMULAIRE :", form.errors) 
    else:
        form = ClasseForm()
    
    return render(request, 'gestion/classes/form.html', {
        'form': form,
        'title': 'Créer une classe',
        'button_text': 'Créer'
    })


@login_required
def modifier_classe(request, pk):
    """Modifier une classe existante"""
    classe = get_object_or_404(Classe, pk=pk)
    
    if request.method == 'POST':
        form = ClasseForm(request.POST, instance=classe)
        if form.is_valid():
            form.save()
            messages.success(request, f'La classe {classe.nom} a été modifiée avec succès.')
            return redirect('detail_classe', pk=classe.pk)
    else:
        form = ClasseForm(instance=classe)
    
    return render(request, 'gestion/classes/form.html', {
        'form': form,
        'title': 'Modifier la classe',
        'button_text': 'Modifier',
        'classe': classe
    })


@login_required
def supprimer_classe(request, pk):
    """Supprimer une classe"""
    classe = get_object_or_404(Classe, pk=pk)
    
    if request.method == 'POST':
        nom = classe.nom
        classe.delete()
        messages.success(request, f'La classe {nom} a été supprimée.')
        return redirect('liste_classes')
    
    return render(request, 'gestion/classes/confirmer_suppression.html', {'classe': classe})

# ========== GESTION DES NOTES ==========

@login_required
def ajouter_note(request, eleve_id=None):
    """Ajouter une note"""
    initial = {}
    if eleve_id:
        eleve = get_object_or_404(Eleve, pk=eleve_id)
        initial['eleve'] = eleve
    
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            messages.success(request, f'Note de {note.valeur}/20 ajoutée pour {note.eleve}.')
            return redirect('detail_eleve', pk=note.eleve.pk)
    else:
        form = NoteForm(initial=initial)
    
    return render(request, 'gestion/notes/form.html', {
        'form': form,
        'title': 'Ajouter une note',
        'button_text': 'Ajouter'
    })


@login_required
def modifier_note(request, pk):
    """Modifier une note"""
    note = get_object_or_404(Note, pk=pk)
    
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, 'La note a été modifiée.')
            return redirect('detail_eleve', pk=note.eleve.pk)
    else:
        form = NoteForm(instance=note)
    
    return render(request, 'gestion/notes/form.html', {
        'form': form,
        'title': 'Modifier la note',
        'button_text': 'Modifier',
        'note': note
    })


@login_required
def supprimer_note(request, pk):
    """Supprimer une note"""
    note = get_object_or_404(Note, pk=pk)
    eleve_pk = note.eleve.pk
    
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'La note a été supprimée.')
        return redirect('detail_eleve', pk=eleve_pk)
    
    return render(request, 'gestion/notes/confirmer_suppression.html', {'note': note})

