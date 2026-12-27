"""Interface logic that can be checked without opening a window."""
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    import tkinter
except ImportError:  # These checks also run on a Python without Tkinter.
    sys.modules['tkinter'] = types.ModuleType('tkinter')
from awaydays import interface, rules


class EnterKey(unittest.TestCase):
    def press(self, page, since_answer):
        game = mock.Mock(page=page, answered=100)
        with mock.patch.object(interface, 'monotonic', return_value=100 + since_answer):
            self.assertEqual(interface.Game.enter(game, None), 'break')
        return game

    def test_double_press_stays_on_the_answer_screen(self):
        for delay in (0, .1, .49):
            self.press('answer', delay).advance.assert_not_called()

    def test_double_press_stays_on_the_result_screen(self):
        self.press('finish', .49).start.assert_not_called()

    def test_later_press_moves_on(self):
        for delay in (.5, 3):
            self.press('answer', delay).advance.assert_called_once_with()

    def test_enter_still_submits_and_starts(self):
        self.press('quiz', 0).submit.assert_called_once_with()
        self.press('home', 0).start.assert_called_once_with(True)
        self.assertEqual(self.press('finish', .5).start.call_count, 1)


class Presentation(unittest.TestCase):
    def test_every_club_question_uses_club_colours(self):
        for group in ('Played for both', 'Scored for both', 'Club legends', 'Finishers', 'Playmakers',
                      'Opposition', 'Hat-tricks', 'Century club'):
            for q in rules.bank[group]:
                self.assertEqual(len(interface.clubs_in(q[1])), 2 if 'both' in group else 1, q[1])
        for group in ('Season scorers', 'Career records', 'Journeymen', 'Career paths', 'Tables', 'Awards'):
            for q in rules.bank[group]:
                self.assertEqual(interface.clubs_in(q[1]), [], q[1])

    def test_paired_clubs_have_different_colours(self):
        for q in rules.bank['Played for both']:
            a, b = interface.clubs_in(q[1])
            self.assertNotEqual(interface.kits[a][0], interface.kits[b][0])

    def test_text_colour(self):
        self.assertEqual(interface.readable('#ffffff'), interface.INK)
        self.assertEqual(interface.readable('#8f0d24'), interface.WHITE)

    def test_shared_result(self):
        results = [('Awards', 'A', 70), ('Clubs', 'B', 0), ('Clubs', 'C', 10)]
        self.assertEqual(interface.share_text(80, results, False),
                         '⚽ Away Days: 80 pts\n✅❌✅ 2/3\nMixed quiz. Can you beat me?')


if __name__ == '__main__':
    unittest.main()
