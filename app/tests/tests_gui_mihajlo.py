"""
    Autor: Mihajlo Sićović

    Python GUI testovi za neke `user_views` kontrolere.
"""

import time

from django.contrib.auth.models import User
from django.utils.dateparse import parse_datetime
from pip._internal.index import collector
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from datetime import datetime, timedelta, timezone

from app.models import Leaderboard, Sticker, Collection, HasSticker
from .base_gui_test import BaseTest


class UserGuiBaseTest(BaseTest):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.BASE_URL = cls.live_server_url
        cls.INDEX_URL = f"{cls.BASE_URL}/"
        cls.DASHBOARD_URL = f"{cls.BASE_URL}/dashboard/"
        cls.STICKERS_URL = f"{cls.BASE_URL}/stickers/"
        cls.PROFILES_URL = f"{cls.BASE_URL}/profiles/"
        cls.LEADERBOARD_URL = f"{cls.BASE_URL}/leaderboard/"
        cls.TRADING_URL = f"{cls.BASE_URL}/trading/"
        cls.PROFILE_URL = f"{cls.BASE_URL}/profile/"
        cls.LOGOUT_URL = f"{cls.BASE_URL}/logout/"

    USERNAME = "mihajlo"
    EMAIL = "mihajlo@gmail.com"
    PASSWORD = "mihajlo123"

    def setUp(self):
        super().setUp()
        self.wait = WebDriverWait(self.driver, 10)
        User.objects.create_user(self.USERNAME, self.EMAIL, self.PASSWORD)
        self.login_user()

    def login_user(self):
        self.driver.get(self.INDEX_URL)

        self.driver.find_element(
            By.NAME,
            "username"
        ).send_keys(self.USERNAME)

        self.driver.find_element(
            By.NAME,
            "password"
        ).send_keys(self.PASSWORD)

        self.driver.find_element(
            By.ID,
            "loginBtn"
        ).click()

        self.wait.until(
            EC.url_contains("/dashboard/")
        )

        self.assertIn(
            "/dashboard/",
            self.driver.current_url
        )

class UserGameTests(UserGuiBaseTest):

    def setUp(self):
        super().setUp()

        self.driver.get(self.DASHBOARD_URL)

        self.canvas = self.wait.until(
            EC.presence_of_element_located(
                (By.ID, "title-canvas")
            )
        )

        # Čekamo da se game.js učita.
        self.wait.until(
            lambda driver:
                driver.execute_script(
                    "return typeof updateGame === 'function';"
                )
        )

        # Zvukovi nisu predmet ovih testova i mogu usporavati izvršavanje.
        self.driver.execute_script(
            """
            if (typeof soundEnabled !== 'undefined') {
                soundEnabled = false;
            }
            """
        )

    # ==========================================================
    # Pomoćne metode
    # ==========================================================

    def get_game_state(self):
        """
        Čita trenutno stanje igre direktno iz game.js promenljivih.
        """
        return self.driver.execute_script(
            """
            return {
                phase: phase,
                selectedItem: selectedItem,
                difficultyIndex: diffIndex,
                difficulty: DIFFICULTIES[diffIndex],

                playerX: player ? player.x : null,
                playerY: player ? player.y : null,

                bulletCount: playerBullets
                    ? playerBullets.length
                    : 0,

                score: typeof score === 'number'
                    ? score
                    : null,

                lives: typeof lives === 'number'
                    ? lives
                    : null,

                gameOver: gameOver,
                gameWon: gameWon,
                finalScore: finalScore,

                awardedSticker: awardedSticker
            };
            """
        )

    def press_key(self, code, key=None):
        """
        Šalje keydown i keyup događaj dokumentu.
        """
        if key is None:
            key = code

        self.driver.execute_script(
            """
            const code = arguments[0];
            const key = arguments[1];

            document.dispatchEvent(
                new KeyboardEvent(
                    'keydown',
                    {
                        code: code,
                        key: key,
                        bubbles: true,
                        cancelable: true
                    }
                )
            );

            document.dispatchEvent(
                new KeyboardEvent(
                    'keyup',
                    {
                        code: code,
                        key: key,
                        bubbles: true,
                        cancelable: true
                    }
                )
            );
            """,
            code,
            key
        )

    def start_game(self):
        """
        Pokreće igru sa title ekrana.
        """
        self.driver.execute_script(
            """
            phase = 'title';
            selectedItem = 0;
            """
        )

        self.press_key(
            "Space",
            " "
        )

        self.wait.until(
            lambda driver:
                driver.execute_script(
                    "return phase;"
                ) == "game"
        )

    def update_game_with_key(self, key_code, seconds=0.15):
        """
        Simulira držanje tastera tokom jednog kontrolisanog
        poziva updateGame().
        """
        self.driver.execute_script(
            """
            const keyCode = arguments[0];
            const duration = arguments[1];

            keys[keyCode] = true;
            updateGame(duration);
            keys[keyCode] = false;
            """,
            key_code,
            seconds
        )

    def submit_test_score(
        self,
        score_value,
        difficulty="EASY",
        won=False
    ):
        """
        Šalje rezultat preko iste submitScore funkcije koju koristi igra.
        """
        self.driver.execute_script(
            """
            scoreSubmitted = false;
            awardedSticker = null;

            submitScore(
                arguments[0],
                arguments[1],
                arguments[2]
            );
            """,
            score_value,
            difficulty,
            won
        )

        self.wait.until(
            lambda driver:
                driver.execute_script(
                    "return phase;"
                ) == "sticker"
        )

    # ==========================================================
    # Pokretanje igre i težina
    # ==========================================================

    def test_game_starts(self):
        initial_state = self.get_game_state()

        self.assertEqual(
            initial_state["phase"],
            "title"
        )

        self.start_game()

        state = self.get_game_state()

        self.assertEqual(
            state["phase"],
            "game"
        )

        self.assertIsNotNone(
            state["playerX"]
        )

        self.assertIsNotNone(
            state["playerY"]
        )

        self.assertEqual(
            state["score"],
            0
        )

    def test_difficulty_can_be_selected(self):
        initial_state = self.get_game_state()

        self.assertEqual(
            initial_state["difficulty"],
            "EASY"
        )

        # Prelazak sa START GAME na DIFFICULTY.
        self.press_key(
            "ArrowDown",
            "ArrowDown"
        )

        state = self.get_game_state()

        self.assertEqual(
            state["selectedItem"],
            1
        )

        # Space menja EASY -> NORMAL.
        self.press_key(
            "Space",
            " "
        )

        state = self.get_game_state()

        self.assertEqual(
            state["difficulty"],
            "NORMAL"
        )

        self.assertEqual(
            state["difficultyIndex"],
            1
        )

    # ==========================================================
    # Pucanje
    # ==========================================================

    def test_shooting_creates_bullet(self):
        self.start_game()

        before = self.get_game_state()

        self.driver.execute_script(
            """
            player.shootCooldown = 0;

            keys['Space'] = true;
            updateGame(0.01);
            keys['Space'] = false;
            """
        )

        after = self.get_game_state()

        self.assertGreater(
            after["bulletCount"],
            before["bulletCount"],
            "Pucanje nije kreiralo novi metak."
        )

    # ==========================================================
    # Kretanje igrača
    # ==========================================================

    def test_player_moves_up(self):
        self.start_game()

        self.driver.execute_script(
            """
            player.y = canvas.height - 100;
            """
        )

        before_y = self.get_game_state()["playerY"]

        self.update_game_with_key(
            "ArrowUp"
        )

        after_y = self.get_game_state()["playerY"]

        self.assertLess(
            after_y,
            before_y,
            "Igrač se nije pomerio nagore."
        )

    def test_player_moves_down(self):
        self.start_game()

        self.driver.execute_script(
            """
            player.y = canvas.height / 2 + 30;
            """
        )

        before_y = self.get_game_state()["playerY"]

        self.update_game_with_key(
            "ArrowDown"
        )

        after_y = self.get_game_state()["playerY"]

        self.assertGreater(
            after_y,
            before_y,
            "Igrač se nije pomerio nadole."
        )

    def test_player_moves_left(self):
        self.start_game()

        self.driver.execute_script(
            """
            player.x = canvas.width / 2;
            """
        )

        before_x = self.get_game_state()["playerX"]

        self.update_game_with_key(
            "ArrowLeft"
        )

        after_x = self.get_game_state()["playerX"]

        self.assertLess(
            after_x,
            before_x,
            "Igrač se nije pomerio ulevo."
        )

    def test_player_moves_right(self):
        self.start_game()

        self.driver.execute_script(
            """
            player.x = canvas.width / 2;
            """
        )

        before_x = self.get_game_state()["playerX"]

        self.update_game_with_key(
            "ArrowRight"
        )

        after_x = self.get_game_state()["playerX"]

        self.assertGreater(
            after_x,
            before_x,
            "Igrač se nije pomerio udesno."
        )

    # ==========================================================
    # Score i život
    # ==========================================================

    def test_score_increases_after_hit(self):
        self.start_game()

        before_score = self.get_game_state()["score"]

        self.driver.execute_script(
            """
            alienShootTimer = 999;

            const alien = aliens.find(
                item => item.alive
            );

            if (!alien) {
                throw new Error(
                    'No alive alien available for test.'
                );
            }

            /*
             * Postavljamo metak direktno unutar vanzemaljca,
             * pa updateGame obrađuje stvarnu collision logiku.
             */
            playerBullets = [{
                x: alien.x + alien.w / 2,
                y: alien.y + alien.h / 2
            }];

            updateGame(0.001);
            """
        )

        after_score = self.get_game_state()["score"]

        self.assertGreater(
            after_score,
            before_score,
            "Score se nije povećao nakon pogotka."
        )

    def test_life_decreases(self):
        self.start_game()

        before_lives = self.get_game_state()["lives"]

        self.driver.execute_script(
            """
            alienShootTimer = 999;

            alienBullets = [{
                x: player.x + player.w / 2,
                y: player.y + player.h / 2
            }];

            updateGame(0.001);
            """
        )

        after_lives = self.get_game_state()["lives"]

        self.assertEqual(
            after_lives,
            before_lives - 1,
            "Broj života se nije smanjio nakon pogotka."
        )

    # ==========================================================
    # Završetak igre
    # ==========================================================

    def test_game_ends(self):
        self.start_game()

        self.driver.execute_script(
            """
            lives = 1;
            score = 250;
            alienShootTimer = 999;

            alienBullets = [{
                x: player.x + player.w / 2,
                y: player.y + player.h / 2
            }];

            updateGame(0.001);
            """
        )

        state = self.get_game_state()

        self.assertTrue(
            state["gameOver"],
            "Igra nije završena kada je korisnik izgubio poslednji život."
        )

        self.assertEqual(
            state["lives"],
            0
        )

        self.assertEqual(
            state["finalScore"],
            250
        )

    # ==========================================================
    # Backend — rezultat i stiker
    # ==========================================================

    def test_result_is_saved_to_leaderboard(self):
        """
        Šalje jedinstven rezultat preko pravog /api/game-over/
        endpointa i zatim ga traži na leaderboard stranici.
        """
        unique_score = (
            700000
            + int(time.time()) % 100000
        )

        self.submit_test_score(
            score_value=unique_score,
            difficulty="EASY",
            won=True
        )

        self.driver.get(
            f"{self.LEADERBOARD_URL}"
            "?difficulty=easy&period=all"
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table tbody")
            )
        )

        score_cells = self.driver.find_elements(
            By.CSS_SELECTOR,
            "table tbody tr td:last-child"
        )

        displayed_scores = [
            cell.text.strip()
            for cell in score_cells
        ]

        self.assertIn(
            str(unique_score),
            displayed_scores,
            "Rezultat igre nije prikazan u leaderboard tabeli."
        )

    def test_user_receives_sticker(self):
        """
        Simulira završenu pobedničku igru sa visokim skorom
        i proverava odgovor game-over endpointa.
        """
        collection = Collection.objects.create(name='Planets', active=1)

        Sticker.objects.create(
            rarity='epic',
            name='Saturn',
            collection=collection,
            src='saturn.png'
        )

        unique_score = (
            900000
            + int(time.time()) % 100000
        )

        self.submit_test_score(
            score_value=unique_score,
            difficulty="HARD",
            won=True
        )

        state = self.get_game_state()

        sticker = state["awardedSticker"]

        self.assertIsNotNone(
            sticker,
            "Pobednička igra nije dodelila stiker korisniku."
        )

        self.assertTrue(
            sticker.get("name"),
            "Dodeljeni stiker nema naziv."
        )

        self.assertTrue(
            sticker.get("rarity"),
            "Dodeljeni stiker nema retkost."
        )

        self.assertTrue(
            sticker.get("collection"),
            "Dodeljeni stiker nema kolekciju."
        )

class UserProfilesTests(UserGuiBaseTest):

    def setUp(self):
        super().setUp()

        User.objects.create_user("sofija", "sofija@gmail.com", "sofija123")
        User.objects.create_user("dusica", "dusica@gmail.com", "dusica123")
        User.objects.create_user("marta", "marta@gmail.com", "marta123")

        self.driver.get(
            self.PROFILES_URL
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.ID, "searchBtn")
            )
        )

    # ---------------------------------------------------------
    # Pomoćne metode
    # ---------------------------------------------------------

    def search_user(self, username):
        search = self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".searchBar input[type='text']")
            )
        )

        search.send_keys(username)

        self.wait.until(
            lambda driver:
            search.get_attribute("value") == username
        )

        self.assertEqual(
            username,
            search.get_attribute("value"),
            "Username nije upisan u polje za pretragu."
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.ID, "searchBtn")
            )
        ).click()

        self.wait.until(
            lambda driver:
            len(driver.find_elements(By.CLASS_NAME, "userRow")) > 0
            or driver.find_element(
                By.ID, "empty"
            ).value_of_css_property("display") != "none"
        )
    # ---------------------------------------------------------
    # Testovi
    # ---------------------------------------------------------

    def test_profiles_page_opens(self):
        """
        Proverava da se stranica uspešno otvara
        i da postoji polje za pretragu.
        """

        self.assertIn(
            "/profiles/",
            self.driver.current_url
        )

        self.assertTrue(
            self.driver.find_element(
                By.ID,
                "searchBtn"
            ).is_displayed()
        )

        self.assertTrue(
            self.driver.find_element(
                By.CSS_SELECTOR,
                "input[type='text']"
            ).is_displayed()
        )

    def test_user_search(self):
        """
        Posle uspešne pretrage pojavljuje se
        bar jedan rezultat.
        """

        self.search_user("du")

        self.wait.until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "userRow")
            )
        )

        results = self.driver.find_elements(
            By.CLASS_NAME,
            "userRow"
        )

        self.assertGreater(
            len(results),
            0
        )

    def test_existing_user_is_displayed(self):
        """
        Pretraga postojećeg korisnika prikazuje
        njegovo korisničko ime.
        """


        existing_user = "marta"

        self.search_user(existing_user)

        self.wait.until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "userRow")
            )
        )

        usernames = [
            row.text.strip()
            for row in self.driver.find_elements(
                By.CLASS_NAME,
                "userRow"
            )
        ]

        self.assertIn(
            existing_user,
            usernames
        )

    def test_non_existing_user_shows_no_results(self):
        self.search_user(
            "selenium_user_that_does_not_exist_12345"
        )

        empty = self.driver.find_element(
            By.ID,
            "empty"
        )

        self.assertTrue(
            empty.is_displayed()
        )

        self.assertEqual(
            empty.text.strip(),
            "No users found"
        )

    def test_profile_can_be_opened_for_viewing(self):
        """
        Klik na rezultat pretrage otvara
        profil korisnika.
        """

        existing_user = "marta"

        self.search_user(existing_user)

        self.wait.until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "userRow")
            )
        )

        row = self.driver.find_element(
            By.CLASS_NAME,
            "userRow"
        )

        row.click()

        self.wait.until(
            EC.url_contains("/profile/")
        )

        heading = self.driver.find_element(
            By.TAG_NAME,
            "h2"
        )

        self.assertIn(
            existing_user,
            heading.text
        )

        self.assertIn(
            "Sticker collection",
            heading.text
        )

class UserLeaderboardTests(UserGuiBaseTest):

    def setUp(self):
        super().setUp()

        user2 = User.objects.create_user("sofija", "sofija@gmail.com", "sofija123")
        user3 = User.objects.create_user("dusica", "dusica@gmail.com", "dusica123")
        user5 = User.objects.create_user("marta", "marta@gmail.com", "marta123")
        user4 = User.objects.get(username="mihajlo")

        user_map = {
            2: user2,
            3: user3,
            4: user4,
            5: user5,
        }

        data = [
            (1, 1500, '2026-01-25 02:17:30.784672', 2, 'hard'),
            (2, 1400, '2026-02-12 22:56:30.785599', 3, 'hard'),
            (3, 1300, '2026-05-20 20:57:30.785924', 4, 'normal'),
            (4, 1200, '2026-03-18 13:27:30.786266', 5, 'easy'),
            (5, 1260, '2026-07-10 17:27:10.855653', 4, 'normal'),
            (6, 760, '2026-07-10 17:29:27.236236', 4, 'easy'),
            (7, 1770, '2026-07-10 18:01:44.235666', 4, 'normal'),
            (8, 1450, '2026-07-01 10:15:22.000000', 2, 'easy'),
            (9, 2380, '2026-07-01 14:32:10.000000', 3, 'easy'),
            (10, 4125, '2026-07-02 09:05:47.000000', 4, 'normal'),
            (11, 5670, '2026-07-02 18:41:33.000000', 5, 'normal'),
            (12, 6895, '2026-07-03 11:28:15.000000', 2, 'hard'),
            (13, 7210, '2026-07-03 20:54:08.000000', 3, 'hard'),
            (14, 3540, '2026-07-04 08:12:51.000000', 4, 'easy'),
            (15, 8765, '2026-07-04 16:39:20.000000', 5, 'hard'),
            (16, 4935, '2026-07-05 13:47:05.000000', 2, 'normal'),
            (17, 9320, '2026-07-05 21:10:44.000000', 3, 'hard'),
            (18, 2785, '2026-07-06 10:03:18.000000', 4, 'easy'),
            (19, 8150, '2026-07-06 19:26:37.000000', 5, 'normal'),
            (20, 9995, '2026-07-07 15:44:12.000000', 2, 'hard'),
            (21, 6375, '2026-07-08 12:17:56.000000', 3, 'normal'),
            (22, 1860, '2026-07-09 09:31:40.000000', 4, 'easy'),
            (23, 7540, '2026-07-09 22:08:13.000000', 5, 'hard'),
            (24, 5280, '2026-07-10 11:55:29.000000', 2, 'normal'),
            (25, 3410, '2026-07-10 17:42:01.000000', 3, 'easy'),
            (26, 9050, '2026-07-11 08:14:45.000000', 4, 'hard'),
            (27, 6625, '2026-07-11 13:50:30.000000', 5, 'normal'),
        ]

        entries = [
            Leaderboard(
                idleaderboard=row[0],
                score=row[1],
                finished_at=parse_datetime(row[2]),
                iduser=user_map[row[3]],
                difficulty=row[4],
            )
            for row in data
        ]

        Leaderboard.objects.bulk_create(entries)

        self.driver.get(self.LEADERBOARD_URL)

        self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table tbody")
            )
        )

    # ==========================================================
    # Pomoćne metode
    # ==========================================================

    def get_leaderboard_rows(self):
        """
        Čita sve validne redove leaderboard tabele.

        Vraća listu oblika:
        [
            {
                "rank": 1,
                "username": "sofija",
                "date": "2026-07-12",
                "score": 500
            }
        ]

        Ako postoji samo poruka 'No leaderboard data.',
        vraća praznu listu.
        """
        table_rows = self.driver.find_elements(
            By.CSS_SELECTOR,
            "table tbody tr"
        )

        rows = []

        for table_row in table_rows:
            cells = table_row.find_elements(
                By.TAG_NAME,
                "td"
            )

            # Red sa porukom o praznoj tabeli nema četiri kolone.
            if len(cells) != 4:
                continue

            rows.append({
                "rank": int(cells[0].text.strip()),
                "username": cells[1].text.strip(),
                "date": cells[2].text.strip(),
                "score": int(cells[3].text.strip()),
            })

        return rows

    def get_select_elements(self):
        """
        Na leaderboard stranici očekujemo dva select elementa:

        1. difficulty
        2. period
        """
        selects = self.driver.find_elements(
            By.CSS_SELECTOR,
            ".top-bar select"
        )

        self.assertGreaterEqual(
            len(selects),
            2,
            "Na leaderboard stranici nisu pronađena dva filtera."
        )

        return selects

    def get_difficulty_select(self):
        """
        Prvi select predstavlja težinu igre.
        """
        return Select(
            self.get_select_elements()[0]
        )

    def get_period_select(self):
        """
        Drugi select predstavlja vremenski period.
        """
        return Select(
            self.get_select_elements()[1]
        )

    def select_period(self, value):
        """
        Bira vremenski period i čeka ponovno učitavanje tabele.
        """
        old_table = self.driver.find_element(
            By.CSS_SELECTOR,
            "table tbody"
        )

        self.get_period_select().select_by_value(
            value
        )

        self.wait.until(
            EC.url_contains(f"period={value}")
        )

        self.wait.until(
            EC.staleness_of(old_table)
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table tbody")
            )
        )

    def select_difficulty(self, value):
        """
        Bira težinu igre i čeka ponovno učitavanje tabele.
        """
        old_table = self.driver.find_element(
            By.CSS_SELECTOR,
            "table tbody"
        )

        self.get_difficulty_select().select_by_value(
            value
        )

        self.wait.until(
            EC.url_contains(f"difficulty={value}")
        )

        self.wait.until(
            EC.staleness_of(old_table)
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table tbody")
            )
        )

    def assert_scores_are_descending(self, rows):
        scores = [
            row["score"]
            for row in rows
        ]

        self.assertEqual(
            scores,
            sorted(scores, reverse=True),
            "Rezultati nisu sortirani opadajuće po skoru."
        )

    # ==========================================================
    # Sortiranje
    # ==========================================================

    def test_results_are_sorted_by_score_descending(self):
        rows = self.get_leaderboard_rows()

        self.assertGreater(
            len(rows),
            0,
            "Za test u bazi mora postojati bar jedan rezultat."
        )

        self.assert_scores_are_descending(
            rows
        )

    # ==========================================================
    # Filteri po vremenskom periodu
    # ==========================================================

    def test_today_filter(self):
        initial_rows = self.get_leaderboard_rows()

        self.select_period("today")

        today_rows = self.get_leaderboard_rows()

        selected_value = (
            self.get_period_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "today"
        )

        today = datetime.now(
            timezone.utc
        ).date().isoformat()

        for row in today_rows:
            self.assertEqual(
                row["date"],
                today,
                "Today filter prikazuje rezultat koji nije od danas."
            )

        self.assertLessEqual(
            len(today_rows),
            len(initial_rows)
        )

        self.assert_scores_are_descending(
            today_rows
        )

    def test_week_filter(self):
        initial_rows = self.get_leaderboard_rows()

        self.select_period("week")

        week_rows = self.get_leaderboard_rows()

        selected_value = (
            self.get_period_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "week"
        )

        oldest_allowed_date = (
            datetime.now(timezone.utc)
            - timedelta(days=7)
        ).date()

        for row in week_rows:
            result_date = datetime.strptime(
                row["date"],
                "%Y-%m-%d"
            ).date()

            self.assertGreaterEqual(
                result_date,
                oldest_allowed_date,
                "Week filter prikazuje rezultat stariji od sedam dana."
            )

        self.assertLessEqual(
            len(week_rows),
            len(initial_rows)
        )

        self.assert_scores_are_descending(
            week_rows
        )

    def test_all_time_filter(self):
        initial_rows = self.get_leaderboard_rows()

        # Prvo menjamo period kako bismo proverili vraćanje na All time.
        self.select_period("today")
        self.select_period("all")

        all_time_rows = self.get_leaderboard_rows()

        selected_value = (
            self.get_period_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "all"
        )

        self.assertEqual(
            all_time_rows,
            initial_rows,
            "All time nije vratio sve početne rezultate."
        )

        self.assert_scores_are_descending(
            all_time_rows
        )

    # ==========================================================
    # Filteri po težini
    # ==========================================================

    def test_easy_difficulty_filter(self):
        self.select_difficulty("easy")

        selected_value = (
            self.get_difficulty_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "easy"
        )

        rows = self.get_leaderboard_rows()

        self.assert_scores_are_descending(
            rows
        )

    def test_normal_difficulty_filter(self):
        """
        U interfejsu je druga težina nazvana Normal.

        Ako vaš HTML koristi value='medium', zameni 'normal'
        sa 'medium' u ovoj metodi.
        """
        self.select_difficulty("easy")
        self.select_difficulty("normal")

        selected_value = (
            self.get_difficulty_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "normal"
        )

        rows = self.get_leaderboard_rows()

        self.assert_scores_are_descending(
            rows
        )

    def test_hard_difficulty_filter(self):
        self.select_difficulty("hard")

        selected_value = (
            self.get_difficulty_select()
            .first_selected_option
            .get_attribute("value")
        )

        self.assertEqual(
            selected_value,
            "hard"
        )

        rows = self.get_leaderboard_rows()

        self.assert_scores_are_descending(
            rows
        )


class UserTradingTests(UserGuiBaseTest):

    # Pošiljalac ponude — isti korisnik iz UserGuiBaseTest.
    SENDER_USERNAME = UserGuiBaseTest.USERNAME
    SENDER_PASSWORD = UserGuiBaseTest.PASSWORD

    # Prilagodi stvarnim podacima drugog običnog korisnika.
    RECEIVER_USERNAME = "marta"
    RECEIVER_EMAIL = "marta@gmail.com"
    RECEIVER_PASSWORD = "marta123"

    def setUp(self):
        super().setUp()

        user5 = User.objects.create_user(self.RECEIVER_USERNAME, self.RECEIVER_EMAIL, self.RECEIVER_PASSWORD)
        user4 = User.objects.get(username=self.SENDER_USERNAME)

        collection = Collection.objects.create(name='Planets', active=1)

        sticker1 = Sticker.objects.create(name='Earth', rarity='common', src='earth.png', collection=collection)
        sticker2 = Sticker.objects.create(name='Mars', rarity='rare', src='mars.png', collection=collection)
        sticker3 = Sticker.objects.create(name='Jupiter', rarity='rare', src='jupiter.png', collection=collection)
        sticker4 = Sticker.objects.create(name='Uranus', rarity='rare', src='uranus.png', collection=collection)
        sticker7 = Sticker.objects.create(name='Saturn', rarity='epic', src='saturn.png', collection=collection)
        sticker8 = Sticker.objects.create(name='Neptune', rarity='epic', src='neptune.png', collection=collection)

        HasSticker.objects.create(iduser_id=user4.id, idsticker_id=sticker1.idsticker, quantity=6)
        HasSticker.objects.create(iduser_id=user4.id, idsticker_id=sticker8.idsticker, quantity=1)
        HasSticker.objects.create(iduser_id=user4.id, idsticker_id=sticker7.idsticker, quantity=1)
        HasSticker.objects.create(iduser_id=user5.id, idsticker_id=sticker2.idsticker, quantity=2)
        HasSticker.objects.create(iduser_id=user5.id, idsticker_id=sticker3.idsticker, quantity=1)
        HasSticker.objects.create(iduser_id=user5.id, idsticker_id=sticker4.idsticker, quantity=4)

        # UserGuiBaseTest je već prijavio pošiljaoca, npr. korisnika sofija.
        self.wait.until(
            EC.url_contains("/dashboard/")
        )

    # ==========================================================
    # Pomoćne metode
    # ==========================================================

    def logout_current_user(self):
        """
        Odjavljuje trenutno prijavljenog korisnika.
        """
        self.driver.get(self.LOGOUT_URL)

        self.wait.until(
            EC.url_contains("/")
        )

    def login_as(self, username, password):
        """
        Prijavljuje prosleđenog korisnika.
        """
        self.driver.get(self.INDEX_URL)

        self.driver.find_element(
            By.NAME,
            "username"
        ).send_keys(username)

        self.driver.find_element(
            By.NAME,
            "password"
        ).send_keys(password)

        self.driver.find_element(
            By.ID,
            "loginBtn"
        ).click()

        self.wait.until(
            EC.url_contains("/dashboard/")
        )

    def switch_to_receiver(self):
        """
        Odjavljuje pošiljaoca i prijavljuje primaoca ponude.
        """
        self.logout_current_user()

        self.login_as(
            self.RECEIVER_USERNAME,
            self.RECEIVER_PASSWORD
        )

    def search_for_user(self, username):
        """
        Otvara Profiles stranicu, pretražuje korisnika i čeka rezultat.
        """
        self.driver.get(self.PROFILES_URL)

        search_input = self.wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".searchBar input[type='text']")
            )
        )

        search_input.send_keys(username)

        self.assertEqual(
            search_input.get_attribute("value"),
            username
        )

        self.wait.until(
            EC.presence_of_element_located(
                (By.ID, "searchBtn")
            )
        ).click()

        self.wait.until(
            lambda driver:
                len(driver.find_elements(
                    By.CLASS_NAME,
                    "userRow"
                )) > 0
                or driver.find_element(
                    By.ID,
                    "empty"
                ).value_of_css_property("display") != "none"
        )

    def open_user_profile(self, username):
        """
        Pretražuje korisnika i otvara njegov profil.
        """
        self.search_for_user(username)

        matching_rows = self.driver.find_elements(
            By.XPATH,
            (
                "//div[contains(@class, 'userRow') "
                f"and normalize-space()='{username}']"
            )
        )

        self.assertGreater(
            len(matching_rows),
            0,
            f'Korisnik "{username}" nije pronađen u rezultatima.'
        )

        row = matching_rows[0]

        row.click()

        self.wait.until(
            EC.url_contains(
                f"/profile/?user={username}"
            )
        )

        heading = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".main > h2")
            )
        )

        self.assertIn(
            username,
            heading.text
        )

    def choose_first_target_sticker(self):
        """
        Na profilu primaoca bira prvi stiker kod kog postoji dugme Trade.

        Vraća naziv izabranog tuđeg stikera.
        """
        trade_buttons = self.driver.find_elements(
            By.CSS_SELECTOR,
            ".sticker-cart .trade-btn"
        )

        if not trade_buttons:
            self.skipTest(
                f'Korisnik "{self.RECEIVER_USERNAME}" nema stiker '
                "koji se može izabrati za trgovinu."
            )

        trade_button = trade_buttons[0]

        target_card = trade_button.find_element(
            By.XPATH,
            "./ancestor::div[contains(@class, 'sticker-cart')][1]"
        )

        info_text = target_card.find_element(
            By.CLASS_NAME,
            "info"
        ).text

        target_sticker_name = None

        for line in info_text.splitlines():
            if line.startswith("Name:"):
                target_sticker_name = (
                    line.replace("Name:", "").strip()
                )
                break

        self.assertTrue(
            target_sticker_name,
            "Nije moguće pročitati naziv tuđeg stikera."
        )

        trade_button.click()

        self.wait.until(
            EC.url_contains("/trade/new/")
        )

        chosen_heading = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".chosen h3")
            )
        )

        self.assertIn(
            self.RECEIVER_USERNAME,
            chosen_heading.text
        )

        chosen_sticker_info = self.driver.find_element(
            By.CSS_SELECTOR,
            ".chosen .sticker-cart"
        ).text

        self.assertIn(
            target_sticker_name,
            chosen_sticker_info
        )

        return target_sticker_name

    def get_own_sticker_select_buttons(self):
        """
        Vraća Select dugmad za stikere koje poseduje pošiljalac.
        """
        return self.driver.find_elements(
            By.CSS_SELECTOR,
            ".sticker-collection .select-btn"
        )

    def select_first_own_sticker_and_send_offer(self):
        """
        Bira prvi raspoloživi sopstveni stiker.

        Klik na Select odmah šalje ponudu kroz create_trade view.
        """
        select_buttons = self.get_own_sticker_select_buttons()

        if not select_buttons:
            self.skipTest(
                f'Korisnik "{self.SENDER_USERNAME}" nema odgovarajući '
                "stiker koji može da ponudi."
            )

        select_button = select_buttons[0]

        own_card = select_button.find_element(
            By.XPATH,
            "./ancestor::div[contains(@class, 'sticker-cart')][1]"
        )

        own_info = own_card.find_element(
            By.CLASS_NAME,
            "info"
        ).text

        own_sticker_name = None

        for line in own_info.splitlines():
            if line.startswith("Name:"):
                own_sticker_name = (
                    line.replace("Name:", "").strip()
                )
                break

        form = select_button.find_element(
            By.XPATH,
            "./ancestor::form[1]"
        )

        my_sticker_id = form.find_element(
            By.CSS_SELECTOR,
            "input[name='my_sticker_id']"
        ).get_attribute("value")

        target_user_id = form.find_element(
            By.CSS_SELECTOR,
            "input[name='target_user_id']"
        ).get_attribute("value")

        target_sticker_id = form.find_element(
            By.CSS_SELECTOR,
            "input[name='target_sticker_id']"
        ).get_attribute("value")

        self.assertTrue(my_sticker_id)
        self.assertTrue(target_user_id)
        self.assertTrue(target_sticker_id)

        select_button.click()

        self.wait.until(
            EC.url_contains("/profiles/")
        )

        return own_sticker_name

    def create_trade_offer_through_gui(self):
        """
        Izvršava ceo tok slanja ponude:
        Profiles → profil primaoca → tuđi stiker → svoj stiker.
        """
        self.open_user_profile(
            self.RECEIVER_USERNAME
        )

        target_sticker = self.choose_first_target_sticker()

        own_sticker = (
            self.select_first_own_sticker_and_send_offer()
        )

        return {
            "target_sticker": target_sticker,
            "own_sticker": own_sticker,
        }

    def open_trading_page(self):
        self.driver.get(self.TRADING_URL)

        self.wait.until(
            EC.presence_of_element_located(
                (By.ID, "incoming-trades")
            )
        )

    def find_incoming_trade_from(self, sender_username):
        """
        Pronalazi karticu ponude konkretnog pošiljaoca.
        """
        cards = self.driver.find_elements(
            By.CSS_SELECTOR,
            ".trade-card"
        )

        for card in cards:
            header = card.find_element(
                By.CLASS_NAME,
                "trade-header"
            ).text

            if sender_username in header:
                return card

        return None

    def create_offer_and_open_as_receiver(self):
        """
        Kreira ponudu kao pošiljalac, zatim se prijavljuje kao primalac
        i otvara Trades stranicu.
        """
        self.create_trade_offer_through_gui()

        self.switch_to_receiver()

        self.open_trading_page()

        self.wait.until(
            lambda driver:
                self.find_incoming_trade_from(
                    self.SENDER_USERNAME
                ) is not None
        )

    # ==========================================================
    # Testovi
    # ==========================================================

    def test_trading_page_opens(self):
        """
        Proverava uspešno otvaranje stranice sa pristiglim ponudama.
        """
        self.open_trading_page()

        self.assertEqual(
            self.driver.current_url,
            self.TRADING_URL
        )

        heading = self.driver.find_element(
            By.CSS_SELECTOR,
            "#incoming-trades h2"
        )

        self.assertEqual(
            heading.text.strip(),
            "Incoming trades"
        )

        self.assertTrue(
            self.driver.find_element(
                By.ID,
                "redirect"
            ).is_displayed()
        )

    def test_target_user_and_sticker_can_be_selected(self):
        """
        Proverava:
        - izbor drugog korisnika;
        - otvaranje njegovog profila;
        - izbor njegovog posedovanog stikera.
        """
        self.open_user_profile(
            self.RECEIVER_USERNAME
        )

        target_sticker_name = (
            self.choose_first_target_sticker()
        )

        self.assertIn(
            "/trade/new/",
            self.driver.current_url
        )

        chosen_card = self.driver.find_element(
            By.CSS_SELECTOR,
            ".chosen .sticker-cart"
        )

        self.assertIn(
            target_sticker_name,
            chosen_card.text
        )

    def test_own_sticker_can_be_selected(self):
        """
        Posle izbora tuđeg stikera proverava da korisnik ima
        ponuđene sopstvene stikere sa dugmetom Select.
        """
        self.open_user_profile(
            self.RECEIVER_USERNAME
        )

        self.choose_first_target_sticker()

        select_buttons = (
            self.get_own_sticker_select_buttons()
        )

        if not select_buttons:
            self.skipTest(
                "Prijavljeni korisnik nema stiker koji može da ponudi."
            )

        first_button = select_buttons[0]

        self.assertTrue(
            first_button.is_displayed()
        )

        self.assertEqual(
            first_button.text.strip(),
            "Select"
        )

        form = first_button.find_element(
            By.XPATH,
            "./ancestor::form[1]"
        )

        self.assertTrue(
            form.find_element(
                By.CSS_SELECTOR,
                "input[name='my_sticker_id']"
            ).get_attribute("value")
        )

    def test_trade_offer_can_be_sent(self):
        """
        Kreira ponudu kroz GUI, prijavljuje primaoca i proverava
        da se ponuda nalazi među pristiglim ponudama.
        """
        self.create_offer_and_open_as_receiver()

        trade_card = self.find_incoming_trade_from(
            self.SENDER_USERNAME
        )

        self.assertIsNotNone(
            trade_card,
            "Poslata ponuda nije prikazana primaocu."
        )

        header = trade_card.find_element(
            By.CLASS_NAME,
            "trade-header"
        )

        self.assertIn(
            self.SENDER_USERNAME,
            header.text
        )

        self.assertEqual(
            len(
                trade_card.find_elements(
                    By.CSS_SELECTOR,
                    "button.accept"
                )
            ),
            1
        )

        self.assertEqual(
            len(
                trade_card.find_elements(
                    By.CSS_SELECTOR,
                    "button.reject"
                )
            ),
            1
        )

    def test_trade_offer_can_be_accepted(self):
        """
        Primalac prihvata ponudu i proverava:
        - prikaz poruke Trade accepted;
        - uklanjanje ponude sa liste.
        """
        self.create_offer_and_open_as_receiver()

        trade_card = self.find_incoming_trade_from(
            self.SENDER_USERNAME
        )

        self.assertIsNotNone(trade_card)

        accept_button = trade_card.find_element(
            By.CSS_SELECTOR,
            "button.accept"
        )

        accept_button.click()

        self.wait.until(
            EC.url_to_be(self.TRADING_URL)
        )

        alert = self.wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".alert.success")
            )
        )

        self.assertEqual(
            alert.text.strip(),
            "Trade accepted!"
        )

        self.assertIsNone(
            self.find_incoming_trade_from(
                self.SENDER_USERNAME
            ),
            "Prihvaćena ponuda je ostala prikazana na listi."
        )

    def test_trade_offer_can_be_rejected(self):
        """
        Primalac odbija ponudu i proverava da ona nestaje sa liste.
        """
        self.create_offer_and_open_as_receiver()

        trade_card = self.find_incoming_trade_from(
            self.SENDER_USERNAME
        )

        self.assertIsNotNone(trade_card)

        reject_button = trade_card.find_element(
            By.CSS_SELECTOR,
            "button.reject"
        )

        reject_button.click()

        self.wait.until(
            EC.url_to_be(self.TRADING_URL)
        )

        self.wait.until(
            lambda driver:
                self.find_incoming_trade_from(
                    self.SENDER_USERNAME
                ) is None
        )

        self.assertIsNone(
            self.find_incoming_trade_from(
                self.SENDER_USERNAME
            ),
            "Odbijena ponuda je ostala prikazana na listi."
        )