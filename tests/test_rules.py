"""Rules tests. Nothing here opens a window.

Run from the repository folder with: python3 -m unittest discover -s tests
"""
import hashlib
import json
import random
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    import tkinter
except ImportError:  # The rules can be tested on a Python without Tkinter.
    sys.modules['tkinter'] = types.ModuleType('tkinter')
import away_days as rules

ALL = [q for group in rules.bank.values() for q in group]
# SHA-256 of the question bank as decoded by the original single-file game,
# including the order of the questions and of the answers within them.
ORIGINAL_BANK = '0d18a47d9a5de3e6b3680de90de4e5e923cf3bfce629b6f182daca7b02f2d3d0'


def question(prompt, period=None):
    found = [q for q in ALL if q[1] == prompt and period in (None, q[2])]
    assert len(found) == 1, (prompt, len(found))
    return found[0]


class QuestionData(unittest.TestCase):
    def test_question_count(self):
        self.assertEqual(len(ALL), 358)

    def test_bank_is_identical_to_the_original(self):
        text = json.dumps(rules.bank, ensure_ascii=False)
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), ORIGINAL_BANK)

    def test_every_question_is_complete(self):
        for category, prompt, period, answers in ALL:
            with self.subTest(prompt=prompt, period=period):
                self.assertTrue(category and prompt and period and answers)


class Match(unittest.TestCase):
    def test_every_full_name_matches_itself(self):
        for q in ALL:
            for name in q[3]:
                with self.subTest(prompt=q[1], name=name):
                    self.assertEqual(rules.match(name, q[3]), name)

    def test_blank_and_wrong_answers(self):
        answers = question('Who played for Arsenal and Chelsea?')[3]
        for typed in ('', '   ', '!?', 'Alan Shearer', 'Anel'):
            self.assertIsNone(rules.match(typed, answers), typed)

    def test_surname_case_accents_and_punctuation(self):
        answers = {'Mesut Özil': '', "N'Golo Kanté": '', 'Robin van Persie': ''}
        for typed, expected in [('ozil', 'Mesut Özil'), ('MESUT OZIL', 'Mesut Özil'),
                                ('ngolo kante', "N'Golo Kanté"), ('van persie', 'Robin van Persie'),
                                ('Persie', 'Robin van Persie'), ('RVP', 'Robin van Persie')]:
            self.assertEqual(rules.match(typed, answers), expected, typed)

    def test_clubs(self):
        answers = {'Manchester United': '', 'Wolverhampton Wanderers': '', 'Arsenal': ''}
        for typed, expected in [('Man Utd', 'Manchester United'), ('wolves', 'Wolverhampton Wanderers'),
                                ('Arsenal FC', 'Arsenal'), ('Manchester', None), ('United', None),
                                ('Man City', None)]:
            self.assertEqual(rules.match(typed, answers), expected, typed)


class Points(unittest.TestCase):
    def test_rarer_answers_score_more(self):
        bands = [(1, 80), (2, 70), (3, 70), (4, 60), (6, 60), (7, 50), (10, 50), (11, 40),
                 (16, 40), (17, 30), (25, 30), (26, 20), (40, 20), (41, 10)]
        for count, expected in bands:
            with mock.patch.dict(rules.freq, {'someone': count}):
                self.assertEqual(rules.points('Someone'), expected, count)

    def test_real_players(self):
        self.assertEqual(rules.points('Bernardo Silva'), 70)
        self.assertEqual(rules.points('David Silva'), 50)

    def test_every_answer_scores(self):
        for q in ALL:
            for name in q[3]:
                self.assertIn(rules.points(name), range(10, 81, 10))


class Questions(unittest.TestCase):
    def setUp(self):
        random.seed(1)
        self.addCleanup(random.seed)
        patch = mock.patch.object(rules, 'history', [])
        patch.start()
        self.addCleanup(patch.stop)

    def test_mixed_round(self):
        for _ in range(200):
            drawn = rules.questions()
            self.assertEqual(len(drawn), 5)
            self.assertEqual(len({rules.identity(q) for q in drawn}), 5)
            self.assertGreaterEqual(sum(q[0] == 'Played for both' for q in drawn), 2)
            self.assertTrue(all(q in ALL for q in drawn))

    def test_pairs_round(self):
        for _ in range(200):
            drawn = rules.questions(True)
            self.assertEqual({q[0] for q in drawn}, {'Played for both'})
            self.assertEqual(len({q[1] for q in drawn}), 5)

    def test_unseen_questions_come_first(self):
        pairs = rules.bank['Played for both']
        unseen = {q[1] for q in pairs[:5]}
        rules.history.extend(rules.identity(q) for q in pairs[5:])
        self.assertEqual({q[1] for q in rules.questions(True)}, unseen)


if __name__ == '__main__':
    unittest.main()
