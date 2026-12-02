"""
    Autor: Mihajlo Sićović, Dušica Tasić, Marta Runtić, Sofija Jovanović

    Modul sadrži Django view funkcije za ulogovanog korisnika.
    Sve funkcije su zaštićene i dostupne isključivo prijavljenim korisnicima.
"""

from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import F

from django.shortcuts import render, get_object_or_404, redirect

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from django.views.decorators.http import require_POST

from app.models import Leaderboard, Sticker, HasSticker, Trade
from app.views.game_views import game


import requests
from django.http import JsonResponse
from django.conf import settings


@login_required
def show_dashboard(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Prikazuje igricu ulogovanom korisniku.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`dashboard.html`
    """
    return render(request, "dashboard.html")


@login_required
def show_leaderboard(request):
    """
        Autor: Sofija Jovanović
        Izmene: Dušica Tasić

        **Opis:**

        Prikazuje tabelu sa rezultatima igre.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`leaderboard.html`
    """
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
    return render(request, "leaderboard.html", context)


@login_required
def show_profile(request):
    """
        Autor: Dušica Tasić

        **Opis:**

        Renderuje stranicu odabranog korisnika i prikazuje njegove
        stikere. Moguće je pritisnuti dugme Trade i na taj način započeti proces
        razmene stikera.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`profile.html`
    """
    username = request.GET.get('user')
    profile_user = get_object_or_404(User, username=username)

    context = {
        'profile_user': profile_user,
        'grouped_stickers': get_grouped_stickers(profile_user),
    }
    return render(request, 'profile.html', context)


@login_required
def select_my_sticker(request, target_user_id, sticker_id):
    """
        Autor: Dušica Tasić

        **Opis:**

        Iz kolekcije svojih stikera korisnik bira jedan koji
        će razmeniti sa drugim korisnikom. U slučaju uspešne razmene stikera,
        korisnik će jedan odabrani stiker izgubiti iz svoje kolekcije.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`tradeMySticker.html`
    """
    target_user = get_object_or_404(User, id=target_user_id)
    target_sticker = get_object_or_404(Sticker, idsticker=sticker_id)

    target_owns = HasSticker.objects.filter(
        iduser=target_user, idsticker=target_sticker, quantity__gt=0
    ).exists()

    if not target_owns:
        messages.error(request, "This user does not have that sticker anymore.")
        target_user = User.objects.get(id=target_user_id)
        return redirect(reverse('profile') + f"?user={target_user.username}")

    context = {
        'target_user': target_user,
        'target_sticker': target_sticker,
        'target_sticker_image': f'stickers/{target_sticker.collection.name}/{target_sticker.src}',
        'grouped_stickers': get_grouped_stickers(request.user),
    }
    return render(request, 'tradeMySticker.html', context)


@login_required
def create_trade(request):
    """
        Autor: Dušica Tasić

        **Opis:**

        Kreira zahtev za razmenom stikera i šalje ga odabranom
        korisniku. Korisnik ne može da zahteva stiker koji drugi korisnik
        ne poseduje.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`tradeMySticker.html`
    """
    if request.method != "POST":
        return redirect('search_profiles')

    target_user = get_object_or_404(User, id=request.POST.get("target_user_id"))
    target_sticker = get_object_or_404(Sticker, idsticker=request.POST.get("target_sticker_id"))
    my_sticker = get_object_or_404(Sticker, idsticker=request.POST.get("my_sticker_id"))

    i_own = HasSticker.objects.filter(
        iduser=request.user, idsticker=my_sticker, quantity__gt=0
    ).exists()
    they_own = HasSticker.objects.filter(
        iduser=target_user, idsticker=target_sticker, quantity__gt=0
    ).exists()

    if not i_own or not they_own:
        messages.error(request, "Trade is not possible.")
        return redirect(reverse('profile') + f"?user={target_user.username}")

    Trade.objects.create(
        user_sender=request.user,
        user_receiver=target_user,
        sticker_sender=my_sticker,
        sticker_receiver=target_sticker,
        created_at=timezone.now(),
    )

    messages.success(request, "Trade sent!")
    return redirect('search_profiles')


@login_required
def show_search_profiles(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Prikazuje stranicu za pretragu profila.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`searchProfiles.html`
    """
    return render(request, "searchProfiles.html")


def get_grouped_stickers(user):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Pomoćna funkcija koja za dati korisnički nalog dohvata sve
        stikere iz baze, proverava količinu koju korisnik poseduje i
        grupiše ih po retkosti (common, rare, epic).

        :returns: Listu stikera grupisanih po retkosti
    """
    rarity_config = [
        ('common', 'white'),
        ('rare', 'royalblue'),
        ('epic', 'rebeccapurple'),
    ]

    owned = HasSticker.objects.filter(iduser=user).values_list('idsticker_id', 'quantity')
    owned_map = dict(owned)

    all_stickers = (
        Sticker.objects
        .select_related('collection')
        .order_by('rarity', 'name')
    )

    grouped = {rarity: [] for rarity, _ in rarity_config}

    for sticker in all_stickers:
        quantity = owned_map.get(sticker.idsticker, 0)
        grouped.setdefault(sticker.rarity, []).append({
            'idsticker': sticker.idsticker,
            'name': sticker.name,
            'collection': sticker.collection.name,
            'quantity': quantity,
            'owned': quantity > 0,
            'image_url': f'stickers/{sticker.collection.name}/{sticker.src}',
        })

    return [
        {'rarity': rarity, 'color': color, 'items': grouped.get(rarity, [])}
        for rarity, color in rarity_config
    ]


@login_required
def show_stickers(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Renderuje stranicu sa kolekcijom stikera ulogovanog korisnika.
        Podatke o vlasništvu i količini dohvata preko zajedničke funkcije
        get_grouped_stickers, koju koristi i AJAX endpoint za osvežavanje.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`stickers.html`
    """
    context = {'grouped_stickers': get_grouped_stickers(request.user)}
    return render(request, 'stickers.html', context)


@login_required
def stickers_data(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Vraća trenutno stanje stiker kolekcije ulogovanog korisnika u
        JSON formatu. Koristi se za AJAX osvežavanje stranice na svakih 5
        sekundi, bez potrebe za ponovnim učitavanjem cele stranice.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        :returns: JSON reprezentaciju liste stikera grupisanih po retkosti
    """
    return JsonResponse({'grouped_stickers': get_grouped_stickers(request.user)})


@login_required
def show_trade_my_sticker(request):
    """
        Autor: Mihajlo Sićović

        **Opis:**

        Renderuje stranicu za razmenu stikera sa drugim korisnikom.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`tradeMySticker.html`
    """
    return render(request, "tradeMySticker.html")


@login_required
def show_trading(request):
    """
        Autor: Dušica Tasić

        **Opis:**

        Renderuje stranicu koja prikazuje sve aktivne zahteve za
        razmenom stikera. Korisnik može da odabere opcije prihvati i odbij
        razmenu.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`trading.html`
    """
    trades = Trade.objects.filter(user_receiver=request.user).select_related(
        'user_sender', 'sticker_sender', 'sticker_receiver'
    )

    trade_data = []
    for trade in trades:
        trade_data.append({
            "trade": trade,
            "give_img": f"stickers/{trade.sticker_receiver.collection.name}/{trade.sticker_receiver.src}",
            "receive_img": f"stickers/{trade.sticker_sender.collection.name}/{trade.sticker_sender.src}",
        })

    return render(request, "trading.html", {"trade_data": trade_data})


@login_required
def respond_to_trade(request, trade_id):
    """
        Autor: Dušica Tasić

        **Opis:**

        U ondosu na opciju koju je korisnik odabrao, prikazuje
        odgovarajuću poruku i briše zahtev za razmenom iz baze. Ponovo se vrši provera
        da li oba korisnika imaju stiker koji predaju drugome. Ako je korisnik
        potvrdio razmenu, sistem vrši zamenu priloženih stikera.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        **Template:**

        :template:`trading.html`
    """
    trade = get_object_or_404(Trade, idtrade=trade_id, user_receiver=request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reject":
            trade.delete()

        elif action == "accept":
            sender_has = HasSticker.objects.filter(
                iduser=trade.user_sender, idsticker=trade.sticker_sender, quantity__gt=0
            ).exists()

            if not sender_has:
                trade.delete()
                messages.error(request, "This trade is no longer available.")
                return redirect("trading")

            receiver_has = HasSticker.objects.filter(
                iduser=trade.user_receiver, idsticker=trade.sticker_receiver, quantity__gt=0
            ).exists()

            if not receiver_has:
                trade.delete()
                messages.error(request, "You don't have the offered sticker anymore.")
                return redirect("trading")

            # sender gubi svoj sticker
            HasSticker.objects.filter(
                iduser=trade.user_sender, idsticker=trade.sticker_sender
            ).update(quantity=F('quantity') - 1)

            # sender dobija receiver-ov sticker
            updated = HasSticker.objects.filter(
                iduser=trade.user_sender, idsticker=trade.sticker_receiver
            ).update(quantity=F('quantity') + 1)
            if not updated:
                HasSticker.objects.create(
                    iduser=trade.user_sender, idsticker=trade.sticker_receiver, quantity=1
                )

            # receiver (ti) gubi svoj sticker
            HasSticker.objects.filter(
                iduser=trade.user_receiver, idsticker=trade.sticker_receiver
            ).update(quantity=F('quantity') - 1)

            # receiver dobija sender-ov sticker
            updated = HasSticker.objects.filter(
                iduser=trade.user_receiver, idsticker=trade.sticker_sender
            ).update(quantity=F('quantity') + 1)
            if not updated:
                HasSticker.objects.create(
                    iduser=trade.user_receiver, idsticker=trade.sticker_sender, quantity=1
                )

            trade.delete()
            messages.success(request, "Trade accepted!")

    return redirect("trading")


@login_required
@require_POST
def game_over(request):
    """
        Autor: Marta Runtić

        **Opis:**

        Obrađuje završetak igre ulogovanog korisnika. Prosleđuje zahtev
        funkciji game koja upisuje ostvareni rezultat u rang-listu i dodeljuje
        odgovarajući stiker korisniku na osnovu ostvarenog uspeha.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        :returns: JSON reprezentacija stanja na kraju igre
    """
    return game(request)


@login_required
def search_profiles(request):
    """
        Autor: Marta Runtić

        **Opis:**

        Vrši pretragu korisnika po delu korisničkog imena i vraća
        rezultate u JSON formatu. Iz rezultata pretrage isključeni su
        trenutno ulogovani korisnik i administratorski nalozi.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        :returns: JSON reprezentacija rezultata pretrage
    """
    query = request.GET.get('q', '').strip()
    users = []

    if query:
        User = get_user_model()
        matched = (
            User.objects
            .filter(username__icontains=query)
            .exclude(id=request.user.id)   # ne prikazuj sebe
            .exclude(is_staff=True)         # ne prikazuj admina
            .values('username')
            [:200]                           # max 200 rezultata
        )
        users = list(matched)

    return JsonResponse({'users': users})


SOUND_IDS = {

    'shoot':     421704,
    'hit':       506587,
    'lifeLost':  391655,
    'gameOver':  475347,
    'waveClear': 397354,
    'win':       843046,
    'sticker':   341695,
}

_SOUND_URLS = {}


def _load_sound_urls():
    """
        Autor: Marta Runtić

        **Opis:**

        Pomoćna funkcija koja prilikom pokretanja aplikacije dohvata
        preview URL adrese zvučnih efekata sa Freesound servisa i čuva ih
        u lokalnoj memoriji radi bržeg pristupa tokom igre.
    """
    global _SOUND_URLS
    if _SOUND_URLS:
        return
    api_key = settings.FREESOUND_API_KEY
    for key, sound_id in SOUND_IDS.items():
        try:
            r = requests.get(
                f"https://freesound.org/apiv2/sounds/{sound_id}/",
                params={'token': api_key},
                timeout=10
            )
            if r.status_code == 200:
                previews = r.json().get('previews', {})
                url = previews.get('preview-hq-mp3') or previews.get('preview-lq-mp3')
                if url:
                    _SOUND_URLS[key] = url
        except requests.RequestException:
            pass

_load_sound_urls()  # poziva se jednom kad se modul učita


def get_sound_urls(request):
    """
        Autor: Marta Runtić

        **Opis:**

        Vraća prethodno učitane URL adrese zvučnih efekata u JSON
        formatu. Frontend koristi ove podatke za reprodukciju zvukova tokom
        igre bez direktnog pristupa Freesound API ključu.

        Pristup je dozvoljen svim korisnicima.

        :returns: JSON reprezentacija zvučnih efekata
    """
    return JsonResponse({'urls': _SOUND_URLS})