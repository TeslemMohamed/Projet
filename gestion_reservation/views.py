from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum, Count
from .models import Reservation, Ressource
from datetime import date

def index(request):
    # Récupérer toutes les réservations
    reservations = Reservation.objects.all().select_related('id_ressource', 'id_user')
    
    # Filtrer par statut si demandé
    statut_filter = request.GET.get('statut')
    if statut_filter:
        reservations = reservations.filter(statut=statut_filter)
    
    # Filtrer par date si demandé
    date_filter = request.GET.get('date')
    if date_filter:
        reservations = reservations.filter(
            Q(date_debut__lte=date_filter) & Q(date_fin__gte=date_filter)
        )
    
    # Calculer les statistiques
    total_reservations = reservations.count()
    montant_total = sum(res.montant_total() for res in reservations)
    
    # Réservations en cours (aujourd'hui)
    aujourdhui = date.today()
    reservations_en_cours = reservations.filter(
        date_debut__lte=aujourdhui,
        date_fin__gte=aujourdhui,
        statut='CONFIRMEE'
    ).count()
    
    # Regrouper par statut
    reservations_par_statut = {}
    for statut_code, statut_label in Reservation.STATUT_CHOICES:
        count = reservations.filter(statut=statut_code).count()
        if count > 0:
            reservations_par_statut[statut_label] = count
    
    context = {
        'reservations': reservations,
        'total_reservations': total_reservations,
        'montant_total': montant_total,
        'reservations_en_cours': reservations_en_cours,
        'reservations_par_statut': reservations_par_statut,
        'statut_filter': statut_filter,
        'date_filter': date_filter,
        'statut_choices': Reservation.STATUT_CHOICES,
    }
    
    return render(request, 'index.html', context)

@login_required
def mes_reservations(request):
    """Vue pour voir ses propres réservations"""
    reservations = Reservation.objects.filter(
        id_user=request.user
    ).select_related('id_ressource')
    
    context = {
        'mes_reservations': reservations,
        'total_montant': sum(res.montant_total() for res in reservations),
    }
    
    return render(request, 'gestion_reservation/mes_reservations.html', context)

@login_required
def creer_reservation(request):
    """Vue pour créer une nouvelle réservation"""
    if request.method == 'POST':
        # Logique de création de réservation
        pass
    
    ressources = Ressource.objects.filter(disponible=True)
    return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})