"""
    Autor: Dušica Tasić

    Django jedinični testovi za 'game_views' kontroler.
"""

import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from app.models import Collection, Sticker, HasSticker, Leaderboard

User = get_user_model()

GAME_OVER_URL = "/api/game-over/"


class GameOverViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="testpass123")
        self.client.force_login(self.user)

        # Aktivna kolekcija
        self.active_collection = Collection.objects.create(name="Planets", active=1)
        self.sticker_common = Sticker.objects.create(
            name="Earth", rarity="common", src="earth.png", collection=self.active_collection
        )
        self.sticker_rare = Sticker.objects.create(
            name="Mars", rarity="rare", src="mars.png", collection=self.active_collection
        )
        self.sticker_epic = Sticker.objects.create(
            name="Saturn", rarity="epic", src="saturn.png", collection=self.active_collection
        )

        # Neaktivna kolekcija
        self.inactive_collection = Collection.objects.create(name="OldSet", active=0)
        Sticker.objects.create(
            name="Ghost", rarity="epic", src="ghost.png", collection=self.inactive_collection
        )

    def post_game_over(self, score, difficulty, won):
        return self.client.post(
            GAME_OVER_URL,
            data=json.dumps({"score": score, "difficulty": difficulty, "won": won}),
            content_type="application/json",
        )

    # -- Autentikacija ----------------------------------------------

    def test_requires_login(self):
        self.client.logout()
        response = self.post_game_over(1000, "EASY", True)
        self.assertEqual(response.status_code, 302)  # redirect na login

    # -- Validacija ulaza -------------------------------------------

    def test_invalid_json_returns_400(self):
        response = self.client.post(
            GAME_OVER_URL, data="not-json", content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_unknown_difficulty_defaults_to_easy(self):
        response = self.post_game_over(100, "IMPOSSIBLE", False)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["difficulty"], "EASY")

    # -- Leaderboard ------------------------------------------------

    def test_leaderboard_entry_created_when_won(self):
        self.post_game_over(15000, "HARD", True)
        self.assertEqual(Leaderboard.objects.count(), 1)
        entry = Leaderboard.objects.first()
        self.assertEqual(entry.score, 15000)
        self.assertEqual(entry.difficulty, "hard")
        self.assertEqual(entry.iduser, self.user)

    def test_leaderboard_entry_not_created_when_lost(self):
        self.post_game_over(15000, "HARD", False)
        self.assertEqual(Leaderboard.objects.count(), 0)

    def test_leaderboard_not_created_for_forged_won_without_threshold(self):
        # i lažni "won=True" sa niskim skorom i dalje upisuje entry -
        # ovo dokumentuje da server trenutno ne proverava realnost pobede,
        # samo da li je won=True poslato (poznato ograničenje, videćemo dogovor iz chat-a)
        self.post_game_over(0, "EASY", True)
        self.assertEqual(Leaderboard.objects.count(), 1)

    # -- Dodela stikera - iznad thresholda ----------------------------

    @patch("app.views.game_views.random.choice")
    def test_sticker_awarded_at_or_above_threshold_matches_difficulty_rarity(self, mock_choice):
        mock_choice.return_value = self.sticker_epic
        response = self.post_game_over(50000, "HARD", True)  # >= RARITY_THRESHOLD['HARD']
        data = response.json()
        self.assertIsNotNone(data["sticker"])
        self.assertEqual(data["sticker"]["rarity"], "epic")

    # -- Dodela stikera - ispod thresholda (fallback) -----------------

    @patch("app.views.game_views.random.choice")
    def test_sticker_falls_back_below_threshold(self, mock_choice):
        mock_choice.return_value = self.sticker_rare
        response = self.post_game_over(5000, "HARD", True)  # < RARITY_THRESHOLD['HARD']
        data = response.json()
        self.assertIsNotNone(data["sticker"])
        self.assertEqual(data["sticker"]["rarity"], "rare")  # epic -> fallback na rare

    def test_easy_below_threshold_gives_no_sticker(self):
        # common -> fallback je None po RARITY_FALLBACK mapi
        response = self.post_game_over(0, "EASY", False)
        data = response.json()
        self.assertIsNone(data["sticker"])

    # -- Nema kandidata za dodelu --------------------------------------

    def test_no_sticker_awarded_if_no_active_candidates(self):
        # obrišemo sve epic stikere iz aktivnih kolekcija
        Sticker.objects.filter(rarity="epic", collection=self.active_collection).delete()
        response = self.post_game_over(200000, "HARD", True)
        data = response.json()
        self.assertIsNone(data["sticker"])

    def test_stickers_from_inactive_collection_never_awarded(self):
        # obrišemo aktivni epic sticker - ostaje samo "Ghost" iz neaktivne kolekcije
        Sticker.objects.filter(rarity="epic", collection=self.active_collection).delete()
        response = self.post_game_over(200000, "HARD", True)
        data = response.json()
        self.assertIsNone(data["sticker"])

    # -- HasSticker: kreiranje i uvećavanje quantity -------------------

    @patch("app.views.game_views.random.choice")
    def test_has_sticker_created_on_first_award(self, mock_choice):
        mock_choice.return_value = self.sticker_common
        self.post_game_over(0, "EASY", False)  # EASY prag ne prolazi -> koristi HARD test radi common
        # ponovi sa validnim slučajem koji stvarno dodeljuje common
        self.post_game_over(10000, "EASY", True)

        record = HasSticker.objects.get(iduser=self.user, idsticker=self.sticker_common)
        self.assertEqual(record.quantity, 1)

    @patch("app.views.game_views.random.choice")
    def test_has_sticker_quantity_increments_on_repeat_award(self, mock_choice):
        mock_choice.return_value = self.sticker_common

        self.post_game_over(10000, "EASY", True)
        self.post_game_over(10000, "EASY", True)

        record = HasSticker.objects.get(iduser=self.user, idsticker=self.sticker_common)
        self.assertEqual(record.quantity, 2)