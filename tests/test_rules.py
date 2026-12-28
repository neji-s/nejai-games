"""Rules tests. Nothing here opens a window or writes a file.

Run from the repository folder with: python3 -m unittest discover -s tests
"""
import datetime
import json
import random
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from awaydays import question_data, rules

# Every question that can be built, including those the game leaves out.
ALL = [q for group in question_data.bank.values() for q in group]
ASKED = [q for group in rules.bank.values() for q in group]


def question(prompt):
    found = [q for q in ALL if q.prompt == prompt]
    assert len(found) == 1, (prompt, len(found))
    return found[0]


def accepted(typed, person):
    """Return how many of the questions this person answers accept what was typed."""
    asked = [q for q in ALL if person in q.answers]
    return sum(rules.match(typed, {person: ''}) == person for q in asked), len(asked)


class QuestionData(unittest.TestCase):
    def test_there_are_plenty_of_complete_questions(self):
        self.assertGreater(len(ALL), 600)
        self.assertEqual(len({q.prompt for q in ALL}), len(ALL))
        for q in ALL:
            self.assertGreaterEqual(len(q.answers), 4, q.prompt)
            self.assertTrue(q.clubs or q.title, q.prompt)
            self.assertTrue(all(q.answers.values()), q.prompt)

    def test_every_drawn_category_exists(self):
        self.assertEqual(set(rules.WEIGHTS), set(question_data.bank))

    def test_every_question_asked_has_an_answer_in_every_tier(self):
        self.assertGreater(len(ASKED), 300)
        for q in ASKED:
            self.assertEqual({rules.points(n, q.kind) for n in q.answers}, {10, 30, 60, 85, 100}, q.prompt)
        self.assertNotIn('Name anyone who scored 100 or more goals.', [q.prompt for q in ASKED])
        self.assertTrue(any(q.kind == 'manager' for q in ASKED))
        self.assertFalse([q for q in ALL if 'first Premier League season' in q.prompt])

    def test_clues_name_only_big_six_clubs(self):
        big_six = {rules.names[c] for c in question_data.BIG_SIX}
        others = set(rules.names.values()) - big_six
        self.assertEqual(len(big_six), 6)
        for q in ALL:
            self.assertLessEqual(set(q.clubs), big_six, q.prompt)
            self.assertFalse([club for club in others if club in q.prompt], q.prompt)
        # Players from the rest of the league still count when no club is named.
        scorers = question('Name anyone who scored 100 or more goals.').answers
        self.assertEqual(rules.match('Le Tissier', scorers), 'Matthew Le Tissier')

    def test_managers(self):
        arsenal = question('Name anyone who has managed Arsenal, caretakers included.').answers
        self.assertEqual(set(arsenal), {'Arsène Wenger', 'Mikel Arteta', 'Unai Emery', 'George Graham', 'Bruce Rioch',
                                        'Stewart Houston', 'Pat Rice', 'Freddie Ljungberg'})
        winners = question('Name a manager who has won the Premier League.').answers
        self.assertEqual(len(winners), 13)
        self.assertEqual(winners['Alex Ferguson'], '13 titles')
        both = question('Name anyone who has both played and managed in the Premier League.').answers
        self.assertIn('Slaven Bilić', both)
        self.assertNotIn('Alan Smith', both)
        for typed, name in [('Fergie', 'Alex Ferguson'), ('Sir Alex Ferguson', 'Alex Ferguson'),
                            ('Pep', 'Pep Guardiola'), ('Big Sam', 'Sam Allardyce'), ('Klopp', 'Jürgen Klopp'),
                            ('Rafa Benitez', 'Rafael Benítez'), ('Mourinho', 'José Mourinho')]:
            everyone = question('Name anyone who has managed in the Premier League.').answers
            self.assertEqual(rules.match(typed, everyone, 'manager'), name)
        self.assertEqual(rules.points('Alex Ferguson', 'manager'), 10)
        self.assertGreater(rules.points('Alan Shearer', 'manager'), rules.points('Alan Shearer'))

    def test_known_facts(self):
        self.assertIn('Thierry Henry', question('Name anyone who played for Arsenal in 2003/04.').answers)
        self.assertNotIn('Thierry Henry', question('Name anyone who played for Arsenal in 1998/99.').answers)
        self.assertEqual(question('Name anyone who played for Arsenal and Chelsea.').answers['Nicolas Anelka'],
                         '65 + 125 games')
        self.assertEqual(set(question('Name a goalkeeper who scored a goal.').answers),
                         {'Peter Schmeichel', 'Brad Friedel', 'Paul Robinson', 'Tim Howard',
                          'Asmir Begovic', 'Alisson Becker'})
        self.assertEqual(len(question('Name a club that has won the Premier League.').answers), 7)

    def test_surname_letters(self):
        for name, letters in [('Robin van Persie', 'VP'), ('Martin Ødegaard', 'O'), ('Ryan Giggs', 'G'),
                              ('Juan Pablo Ángel', 'A'), ('Edwin van der Sar', 'VDS')]:
            self.assertEqual(question_data.initials(name), set(letters))


class Match(unittest.TestCase):
    def test_every_full_name_matches_itself(self):
        for q in ALL:
            for name in q.answers:
                self.assertEqual(rules.clean(rules.match(name, {name: ''})), rules.clean(name))

    def test_full_names_never_match_someone_else(self):
        # A name only competes with names it could match: same ending, alias or familiar form.
        everyone = {p['name'] for p in rules.players}
        index = defaultdict(set)
        for n in everyone:
            for key in {rules.clean(n), rules.familiar(n), *rules.endings(n)}:
                index[key].add(n)
        crossed = set()
        for typed in everyone:
            key = rules.clean(typed)
            rivals = index[key] | index[rules.familiar(typed)] | index[rules.clean(rules.aliases.get(key, key))]
            for n in rivals - {typed}:
                if len(typed.split()) > 1 and rules.match(typed, {n: ''}):
                    crossed.add((typed, n))
        self.assertEqual(crossed, set())

    def test_blank_and_wrong_answers(self):
        answers = question('Name anyone who played for Arsenal and Chelsea.').answers
        for typed in ('', '   ', '!?', 'Alan Shearer', 'Anel'):
            self.assertIsNone(rules.match(typed, answers), typed)

    def test_surname_case_accents_and_punctuation(self):
        answers = {'Mesut Özil': '', "N'Golo Kanté": '', 'Robin van Persie': ''}
        for typed, expected in [('ozil', 'Mesut Özil'), ('MESUT OZIL', 'Mesut Özil'),
                                ('ngolo kante', "N'Golo Kanté"), ('van persie', 'Robin van Persie'),
                                ('Persie', 'Robin van Persie'), ('RVP', 'Robin van Persie')]:
            self.assertEqual(rules.match(typed, answers), expected, typed)

    def test_other_names(self):
        for typed, person in [('Solskjaer', 'Ole Gunnar Solskjær'), ('Solskjær', 'Ole Gunnar Solskjær'),
                              ('Javier Hernandez', 'Chicharito'), ('Javier Hernández', 'Chicharito'),
                              ('Juninho', 'Juninho Paulista'), ('Alisson', 'Alisson Becker'),
                              ('Dele', 'Dele Alli'), ('Daniel Welbeck', 'Danny Welbeck'),
                              ('Emi Martinez', 'Emiliano Martínez'), ('Andy Cole', 'Andrew Cole'),
                              ('Jimmy Hasselbaink', 'Jimmy Floyd Hasselbaink'),
                              ('Ruud van Nistelrooy', 'Ruud van Nistelrooij'),
                              ('Matt Le Tissier', 'Matthew Le Tissier'), ('Kepa', 'Kepa Arrizabalaga')]:
            hits, asked = accepted(typed, person)
            self.assertEqual(hits, asked, typed)
            self.assertGreater(asked, 0, typed)

    def test_aliases_lead_to_real_answers(self):
        for typed, target in rules.aliases.items():
            self.assertTrue(target in rules.names or any(rules.clean(target) in s for s in rules.scores.values()), (typed, target))

    def test_shared_surname_awards_the_least_famous(self):
        keanes = question('Name anyone who played for Man United.').answers
        self.assertEqual(rules.match('Keane', keanes), 'Will Keane')
        self.assertEqual(rules.match('Roy Keane', keanes), 'Roy Keane')
        answers = question('Name anyone who played for Man City.').answers
        best = max(rules.points(n) for n in answers if n.split()[-1] == 'Silva')
        self.assertEqual(rules.points(rules.match('Silva', answers)), best)
        self.assertEqual(rules.match('David Silva', answers), 'David Silva')

    def test_clubs(self):
        answers = {'Manchester United': '', 'Wolverhampton Wanderers': '', 'Arsenal': '', 'West Ham United': ''}
        for typed, expected in [('Man Utd', 'Manchester United'), ('wolves', 'Wolverhampton Wanderers'),
                                ('Arsenal FC', 'Arsenal'), ('Manchester', None), ('United', None),
                                ('Man City', None), ('West', None), ('West Ham', 'West Ham United')]:
            self.assertEqual(rules.match(typed, answers, 'club'), expected, typed)
        for club, short in rules.names.items():
            self.assertEqual(rules.match(short, {club: ''}, 'club'), club)


class Points(unittest.TestCase):
    def test_every_answer_scores(self):
        for q in ALL:
            for name in q.answers:
                self.assertIn(rules.points(name, q.kind), (10, 30, 60, 85, 100))

    def test_famous_players_score_less_than_forgotten_ones(self):
        for famous, forgotten in [('John Terry', 'Jimmy Bullard'), ('Roy Keane', 'Faustino Asprilla'),
                                  ('Alan Shearer', 'Matty Appleby')]:
            self.assertLess(rules.points(famous), rules.points(forgotten))
        self.assertEqual(rules.points('Alan Shearer'), 10)
        self.assertEqual(rules.points('Swindon Town', 'club'), 100)

    def test_tiers(self):
        for value, name in [(10, 'Tap-in'), (30, 'Solid finish'), (60, 'Worldie'),
                            (85, 'Puskas worthy'), (100, 'Only the away end knows')]:
            self.assertEqual(rules.tier(value), name)


class Questions(unittest.TestCase):
    def setUp(self):
        random.seed(1)
        self.addCleanup(random.seed)
        patch = mock.patch.object(rules, 'history', [])
        patch.start()
        self.addCleanup(patch.stop)

    def test_mixed_match(self):
        for _ in range(100):
            drawn = rules.questions('mixed')
            self.assertEqual(len({q.category for q in drawn}), 5)
            self.assertTrue(all(q in ASKED for q in drawn))

    def test_typos_are_suggested(self):
        for typed, kind, wanted in [('Drogbaa', 'player', 'Didier Drogba'), ('Thiery Henry', 'player', 'Thierry Henry'),
                                    ('Rooni', 'player', 'Wayne Rooney'), ('Matt Letisier', 'player', 'Matthew Le Tissier'),
                                    ('Smiht', 'player', 'Smith'), ('Mourihno', 'manager', 'José Mourinho'),
                                    ('Totenham', 'club', 'Tottenham Hotspur')]:
            self.assertIn(wanted, rules.suggest(typed, kind), typed)

    def test_real_names_and_nonsense_have_no_suggestions(self):
        for typed in ('Wright', 'Thierry Henry', 'Thierry', 'Drogba', 'mo salah', 'Matt Le Tissier', 'Zzzz', 'asdfgh', 'Roy', ''):
            self.assertEqual(rules.suggest(typed), [], typed)
        # A player is not a misspelt manager.
        self.assertEqual(rules.suggest('Drogba', 'manager'), [])

    def test_unseen_questions_come_first(self):
        managers = rules.bank['In the dugout']
        rules.history.extend(q.prompt for q in managers[1:])
        self.assertEqual(rules.draw(['In the dugout'], random, rules.history), [managers[0]])

    def test_daily_match_depends_only_on_the_date(self):
        day = datetime.date(2027, 1, 5)
        first = rules.questions('daily', day)
        random.seed(99)
        rules.history.extend(q.prompt for q in first)
        self.assertEqual(rules.questions('daily', day), first)
        self.assertNotEqual(rules.questions('daily', day + datetime.timedelta(1)), first)
        self.assertEqual(rules.daily_number(rules.FIRST_DAILY), 1)

    def test_daily_result_is_kept_for_the_day(self):
        day = datetime.date(2027, 1, 5)
        results = [('Spurs', 'Paul Shepherd', 100, 100)] * 5
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(rules, 'daily_file', Path(folder) / 'daily.json'):
            self.assertIsNone(rules.daily_result(day))
            rules.save_daily(rules.daily_number(day), 500, results)
            self.assertEqual(rules.daily_result(day), (500, results))
            self.assertIsNone(rules.daily_result(day + datetime.timedelta(1)))
            for broken in ('nonsense', '[]', json.dumps({'number': rules.daily_number(day)})):
                rules.daily_file.write_text(broken)
                self.assertIsNone(rules.daily_result(day))

    def test_saved_files_are_beside_the_launcher(self):
        folder = Path(__file__).resolve().parent.parent
        self.assertEqual(rules.history_file, folder / '.away_days_history.json')
        self.assertEqual(rules.daily_file, folder / '.away_days_daily.json')


if __name__ == '__main__':
    unittest.main()
