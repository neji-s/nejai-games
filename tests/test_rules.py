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

ALL = [q for group in rules.bank.values() for q in group]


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
        self.assertGreater(len(ALL), 1200)
        self.assertEqual(len({q.prompt for q in ALL}), len(ALL))
        for q in ALL:
            self.assertGreaterEqual(len(q.answers), 5, q.prompt)
            self.assertTrue(q.clubs or q.title, q.prompt)
            self.assertTrue(all(q.answers.values()), q.prompt)

    def test_every_drawn_category_exists(self):
        self.assertEqual({'Played for both', *rules.WEIGHTS}, set(rules.bank))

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
            self.assertTrue(target in rules.names or rules.clean(target) in rules.people, (typed, target))

    def test_shared_surname_awards_the_highest_score(self):
        answers = question('Name anyone who played for Man City.').answers
        best = max(rules.points(n) for n in answers if n.split()[-1] == 'Silva')
        self.assertEqual(rules.points(rules.match('Silva', answers)), best)
        self.assertEqual(rules.match('David Silva', answers), 'David Silva')

    def test_clubs(self):
        answers = {'Manchester United': '', 'Wolverhampton Wanderers': '', 'Arsenal': '', 'West Ham United': ''}
        for typed, expected in [('Man Utd', 'Manchester United'), ('wolves', 'Wolverhampton Wanderers'),
                                ('Arsenal FC', 'Arsenal'), ('Manchester', None), ('United', None),
                                ('Man City', None), ('West', None), ('West Ham', 'West Ham United')]:
            self.assertEqual(rules.match(typed, answers), expected, typed)
        for club, short in rules.names.items():
            self.assertEqual(rules.match(short, {club: ''}), club)


class Points(unittest.TestCase):
    def test_every_answer_scores(self):
        for q in ALL:
            for name in q.answers:
                self.assertIn(rules.points(name), range(10, 101, 10))

    def test_famous_players_score_less_than_forgotten_ones(self):
        for famous, forgotten in [('John Terry', 'Jimmy Bullard'), ('Roy Keane', 'Faustino Asprilla'),
                                  ('Alan Shearer', 'Matty Appleby')]:
            self.assertLess(rules.points(famous), rules.points(forgotten))
        self.assertEqual(rules.points('Alan Shearer'), 10)
        self.assertEqual(rules.points('Swindon Town'), 100)

    def test_tiers(self):
        for value, name in [(10, 'Tap-in'), (30, 'Tap-in'), (40, 'Solid finish'), (60, 'Solid finish'),
                            (70, 'Worldie'), (90, 'Worldie'), (100, 'Only the away end knows')]:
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
            self.assertEqual(sum(q.category == 'Played for both' for q in drawn), 1)

    def test_two_clubs_match(self):
        for _ in range(100):
            drawn = rules.questions('pairs')
            self.assertEqual({q.category for q in drawn}, {'Played for both'})
            self.assertEqual(len({club for q in drawn for club in q.clubs}), 10)

    def test_unseen_questions_come_first(self):
        pairs = rules.bank['Played for both']
        rules.history.extend(q.prompt for q in pairs[1:])
        self.assertIn(pairs[0], rules.questions('pairs'))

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
        results = [('Leeds United', 'Paul Shepherd', 100, 100)] * 5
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
