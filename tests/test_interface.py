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
from awaydays import interface


class EnterKey(unittest.TestCase):
    def press(self, page, since_answer):
        game = mock.Mock(page=page, answered=100)
        with mock.patch.object(interface, 'monotonic', return_value=100 + since_answer):
            self.assertEqual(interface.Game.enter(game, None), 'break')
        return game

    def test_double_press_stays_on_the_answer_screen(self):
        for delay in (0, .1, .49):
            self.press('answer', delay).advance.assert_not_called()

    def test_later_press_moves_on(self):
        for delay in (.5, 3):
            self.press('answer', delay).advance.assert_called_once_with()

    def test_enter_still_submits_and_starts(self):
        self.press('quiz', 0).submit.assert_called_once_with()
        self.press('home', 0).start.assert_called_once_with(True)
        self.assertEqual(self.press('finish', 0).start.call_count, 1)


if __name__ == '__main__':
    unittest.main()
