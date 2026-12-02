"""
    Autor: Marta Runtić, Dušica Tasić

    Modul koji po završetku igre određuje stikere koje korisnik osvaja.
"""

import json
import random
from datetime import datetime, timezone
from app.models import Leaderboard, Sticker, Collection
from django.http import JsonResponse


RARITY_MAP = {
    'EASY':   'common',
    'NORMAL': 'rare',
    'HARD':   'epic',
}

RARITY_FALLBACK = {
    'epic': 'rare',
    'rare': 'common',
    'common': None,
}


RARITY_THRESHOLD = {
    'EASY': 10000,
    'NORMAL': 25000,
    'HARD': 50000
}


def game(request):
    """
        Autor: Marta Runtić

        **Opis:**

        Obrađuje završetak igre ulogovanog korisnika. Na osnovu
        prosleđenog rezultata i težine igre upisuje ostvareni skor u
        rang-listu, određuje retkost stikera koji korisnik osvaja i
        dodeljuje odgovarajući stiker iz aktivnih kolekcija. Kao rezultat
        vraća ostvareni skor, težinu igre i informacije o osvojenom
        stikeru u JSON formatu.

        Pristup je dozvoljen samo ulogovanim korisnicima.

        :returns: JSON reprezentacija stanja na kraju igre
    """

    try:
        data       = json.loads(request.body)
        score      = int(data.get('score', 0))
        difficulty = data.get('difficulty', 'EASY').upper()
        won        = bool(data.get('won', False))
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid data'}, status=400)

    if difficulty not in RARITY_MAP:
        difficulty = 'EASY'

    awarded_sticker = None

    # 1. Sačuvaj skor u leaderboard
    if won:
        Leaderboard.objects.create(
            score=score,
            finished_at=datetime.now(tz=timezone.utc),
            iduser=request.user,
            difficulty=difficulty.lower(),
        )

        # 2. Odredi retkost stikera
        rarity = RARITY_MAP[difficulty]

        if score < RARITY_THRESHOLD[difficulty]:
            rarity = RARITY_FALLBACK.get(rarity)

        if rarity is not None:
            # Uzmi stikere iz aktivnih kolekcija odgovarajuće retkosti
            active_collections = Collection.objects.filter(active=1)
            candidates = Sticker.objects.filter(
                rarity=rarity,
                collection__in=active_collections
            )

            if candidates.exists():
                sticker = random.choice(list(candidates))

                # Dodaj stiker korisniku (ili povećaj količinu)
                from django.db import connection

                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT quantity FROM has_sticker WHERE idUSER = %s AND idSTICKER = %s",
                        [request.user.id, sticker.idsticker]
                    )
                    row = cursor.fetchone()
                    if row:
                        cursor.execute(
                            "UPDATE has_sticker SET quantity = %s WHERE idUSER = %s AND idSTICKER = %s",
                            [row[0] + 1, request.user.id, sticker.idsticker]
                        )
                    else:
                        cursor.execute(
                            "INSERT INTO has_sticker (idUSER, idSTICKER, quantity) VALUES (%s, %s, %s)",
                            [request.user.id, sticker.idsticker, 1]
                        )
                awarded_sticker = {
                    'name':       sticker.name,
                    'rarity':     sticker.rarity,
                    'collection': sticker.collection.name,
                    'src':        sticker.src,
                }

    return JsonResponse({
        'score':      score,
        'difficulty': difficulty,
        'sticker':    awarded_sticker,
    })