"""Checks the question generator on a tiny invented source file."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import generate_questions as generator

ROWS = """player_id,player,season,team,opponent,goals,assists
1,Player One,1992–93,Arsenal,Chelsea,3,0
1,Player One,1993–94,Chelsea,Arsenal,0,1
2,Player Two,1992–93,Arsenal,Chelsea,1,0
2,Player Two,2026–27,Chelsea,Arsenal,5,0
"""


class Generator(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        (Path(folder.name) / 'data').mkdir()
        (Path(folder.name) / 'data' / 'player_matches.csv').write_text(ROWS, encoding='utf-8')
        self.totals = generator.Totals(folder.name)

    def test_totals_ignore_seasons_after_the_quiz_period(self):
        self.assertEqual(self.totals.goals, {'1': 3, '2': 1})
        self.assertEqual(self.totals.hat_tricks['Arsenal'], {'1': 1})

    def test_pairs(self):
        bank = generator.build(self.totals)
        played = bank['Played for both'][0]
        self.assertEqual(played['question'], 'Who played for Arsenal and Chelsea?')
        self.assertEqual(played['answers'], {'Player One': '1 + 1 games'})
        self.assertEqual(bank['Scored for both'][0]['answers'], {})

    def test_differences_are_reported(self):
        def bank(**answers):
            return {'Group': [{'question': 'Who?', 'period': 'Then', 'answers': answers}]}
        self.assertEqual(generator.differences(bank(A='1'), bank(A='1')), [])
        self.assertEqual(len(generator.differences(bank(A='1', B='2'), bank(A='3', C='4'))), 3)
        self.assertEqual(len(generator.differences(bank(A='1'), {})), 1)


if __name__ == '__main__':
    unittest.main()
