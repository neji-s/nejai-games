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
from awaydays import flight, interface, rules, style


class EnterKey(unittest.TestCase):
    def press(self, page, since_answer, mode='mixed'):
        game = mock.Mock(page=page, answered=100, mode=mode)
        with mock.patch.object(interface, 'monotonic', return_value=100 + since_answer):
            self.assertEqual(interface.Game.enter(game, None), 'break')
        return game

    def test_double_press_does_not_skip_a_screen(self):
        for delay in (0, .1, .49):
            self.press('flight', delay).answer.assert_not_called()
            self.press('answer', delay).advance.assert_not_called()
            self.press('finish', delay).start.assert_not_called()
            self.press('finish', delay, 'daily').home.assert_not_called()

    def test_later_press_moves_on(self):
        for delay in (.5, 3):
            self.press('flight', delay).answer.assert_called_once_with()
            self.press('answer', delay).advance.assert_called_once_with()
            self.press('finish', delay).start.assert_called_once()
            self.press('finish', delay, 'daily').home.assert_called_once_with()

    def test_enter_still_submits_and_starts(self):
        self.press('quiz', 0).submit.assert_called_once_with()
        self.press('home', 0).kick_off.assert_called_once_with()


class Presentation(unittest.TestCase):
    def test_every_club_has_colours(self):
        for short in rules.names.values():
            self.assertIn(short, style.kits)

    def test_text_colour(self):
        self.assertEqual(style.readable('#ffffff'), style.INK)
        self.assertEqual(style.readable('#8f0d24'), style.WHITE)

    def test_shared_result(self):
        results = [('Leeds', 'A', 100, 100), ('Clubs', 'B', 0, 0), ('Leeds', 'C', 20, 20),
                   ('Leeds', 'D', 70, 70), ('Leeds', 'E', 50, 50)]
        self.assertEqual(interface.share_text(240, results, 'daily', 12),
                         'Away Days #12: 240 pts\n⭐❌✅⚡⚽\nBest: Only the away end knows\nCan you beat me?')
        self.assertTrue(interface.share_text(0, results[1:2], 'mixed').startswith('Away Days, mixed: 0 pts'))

    def test_rarer_answers_fly_higher(self):
        heights = [flight.height(p) for p in range(10, 101, 10)]
        self.assertEqual(heights, sorted(set(heights)))
        for p in range(10, 101, 10):
            self.assertAlmostEqual(flight.points_at(flight.height(p)), p)


if __name__ == '__main__':
    unittest.main()
