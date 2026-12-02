"""
    Autor: Mihajlo Sićović, Sofija Jovanović

    Modul sadrži Django view funkcije za goste.
"""

from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import timedelta
from app.models import Sticker, Leaderboard


def show_guest_dashboard(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Prikazuje gostu igricu.
        Admin i ulogovani korisnik će biti preusmereni
        na svoje respektivne stranice.

        **Template:**

        :template:`guest/dashboard.html`
    """
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("admin_users")
        else:
            return redirect("dashboard")

    return render(request, "guest/dashboard.html")


def show_guest_leaderboard(request):
    """
        Autor: Sofija Jovanović
        Izmene: Dušica Tasić

        **Opis:**

        Prikazuje rang listu za goste.

        Omogućava filtriranje rezultata po:
        - vremenskom periodu (Today, Week, All time);
        - težini igre (Easy, Medium, Hard).

        Rezultati se dohvataju iz baze, filtriraju prema izabranim
        parametrima i prikazuju sortirani opadajuće po broju osvojenih
        poena.

        Ako je korisnik već prijavljen:
        - administrator se preusmerava na administratorski panel;
        - običan korisnik na korisnički dashboard.

        **Template:**

        :template:`guest/leaderboard.html`
    """

    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("admin_users")
        else:
            return redirect("dashboard")

    period = request.GET.get("period", "all")
    difficulty = request.GET.get("difficulty", "normal")

    leaderboard = Leaderboard.objects.all()

    if period == "today":
        today = timezone.now().date()
        leaderboard = leaderboard.filter(finished_at__date=today)

    elif period == "week":
        week_ago = timezone.now() - timedelta(days=7)
        leaderboard = leaderboard.filter(finished_at__gte=week_ago)

    leaderboard = leaderboard.filter(difficulty=difficulty.lower())

    leaderboard = leaderboard.order_by("-score")[:100]
    context = {
        "leaderboard": leaderboard,
        "period": period,
        "difficulty": difficulty,
    }
    return render(request, "guest/leaderboard.html", context)



def show_guest_stickers(request):
    """
        Autor: Sofija Jovanović

        **Opis:**

        Prikazuje kolekciju stikera dostupnu gostima.

        Dohvata sve stikere iz baze i grupiše ih po retkosti:
        - common;
        - rare;
        - epic.

        Ako je korisnik već prijavljen:
        - administrator se preusmerava na administratorski panel;
        - običan korisnik na korisnički dashboard.

        **Template:**

        :template:`guest/stickers.html`
    """

    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("admin_users")
        else:
            return redirect("dashboard")

    context = {
        "common_stickers": Sticker.objects.filter(rarity="common"),
        "rare_stickers": Sticker.objects.filter(rarity="rare"),
        "epic_stickers": Sticker.objects.filter(rarity="epic"),
    }
    return render(request, "guest/stickers.html", context)