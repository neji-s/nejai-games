"""Interface logic that can be checked without opening a window."""
import random
import sys
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    import tkinter
except ImportError:  # These checks also run on a Python without Tkinter.
    sys.modules['tkinter'] = mock.MagicMock()
from awaydays import goals, interface, journey, rules, sounds, stage, style


class EnterKey(unittest.TestCase):
    def press(self, page, since_answer, mode='mixed'):
        game = mock.Mock(page=page, answered=100, mode=mode)
        with mock.patch.object(interface, 'monotonic', return_value=100 + since_answer):
            self.assertEqual(interface.Game.enter(game, None), 'break')
        return game

    def test_double_press_does_not_skip_a_screen(self):
        for delay in (0, .1, .49):
            self.press('goal', delay).answer.assert_not_called()
            self.press('answer', delay).advance.assert_not_called()
            self.press('finish', delay).start.assert_not_called()
            self.press('finish', delay, 'daily').home.assert_not_called()

    def test_later_press_moves_on(self):
        for delay in (.5, 3):
            self.press('goal', delay).answer.assert_called_once_with()
            self.press('answer', delay).advance.assert_called_once_with()
            self.press('finish', delay).start.assert_called_once()
            self.press('finish', delay, 'daily').home.assert_called_once_with()

    def test_enter_still_submits_and_starts(self):
        self.press('quiz', 0).submit.assert_called_once_with()
        self.press('home', 0).kick_off.assert_called_once_with()


class Typos(unittest.TestCase):
    def game(self, typed, left=15):
        game = mock.Mock(page='quiz', offered=[], asked=set(), timed=True, end=100 + left, typed=None,
                         answers={'Didier Drogba': ''}, question=mock.Mock(kind='player'))
        game.entry.get.return_value = typed
        return game

    def submit(self, game, now=100):
        with mock.patch.object(interface, 'monotonic', return_value=now):
            interface.Game.submit(game)

    def test_a_typo_is_offered_and_anything_else_is_final(self):
        game = self.game('Drogbaa')
        self.submit(game)
        game.offer.assert_called_once_with('Drogbaa', ['Didier Drogba'])
        game.choose.assert_not_called()
        for typed in ('drogba', 'Wright', 'zzzz'):
            game = self.game(typed)
            self.submit(game)
            game.offer.assert_not_called()
            game.choose.assert_called_once_with(typed)

    def test_the_same_typo_twice_is_final(self):
        game = self.game('Drogbaa')
        game.asked.add('Drogbaa')
        self.submit(game)
        game.choose.assert_called_once_with('Drogbaa')

    def test_enter_picks_the_first_suggestion_but_not_by_a_double_press(self):
        game = self.game('Drogbaa')
        game.offered, game.typed, game.offered_at = ['Didier Drogba'], 'Drogbaa', 100
        self.submit(game, 100.2)
        game.choose.assert_not_called()
        self.submit(game, 100.6)
        game.choose.assert_called_once_with('Didier Drogba')


class Presentation(unittest.TestCase):
    def test_every_club_has_colours(self):
        for short in rules.names.values():
            self.assertIn(short, style.kits)

    def test_text_colour(self):
        self.assertEqual(style.readable('#ffffff'), style.INK)
        self.assertEqual(style.readable('#8f0d24'), style.WHITE)

    def test_shared_result(self):
        results = [('Leeds', 'A', 100, 100), ('Clubs', 'B', 0, 0), ('Leeds', 'C', 10, 10),
                   ('Leeds', 'D', 60, 60), ('Leeds', 'E', 85, 85)]
        self.assertEqual(interface.share_text(255, results, 'daily', 12),
                         'Away Days #12: 255 pts\n⭐❌✅⚡🏆\nBest: Only the away end knows\nCan you beat me?')
        self.assertTrue(interface.share_text(0, results[1:2], 'mixed').startswith('Away Days, mixed: 0 pts'))


class Goals(unittest.TestCase):
    def script(self, scene, seed):
        with mock.patch.object(stage.Ball, '__init__', lambda ball, start, moves: ball.__dict__.update(start=start, moves=moves)):
            s = scene(goals.strip('#ff0000', '#ffffff'), goals.strip('#0000ff', '#ffffff'), random.Random(seed))
            return s, stage.Ball(*s.ball)

    def test_every_tier_has_a_goal(self):
        self.assertEqual(set(goals.SCENES), {name for _, name in rules.TIERS} | {None})
        self.assertEqual(set(goals.COLOURS), {name for _, name in rules.TIERS})
        self.assertEqual(set(interface.MARKS), set(goals.COLOURS))

    def test_the_ball_crosses_the_line_between_the_posts(self):
        for tier, scenes in goals.SCENES.items():
            for seed in range(4) if tier else ():
                s, ball = self.script(scenes[-1], seed)
                crossed = next(t / 100 for t in range(1000) if ball.at(t / 100)[2] <= 0)
                x, y, _ = ball.at(crossed)
                self.assertLess(abs(x), 3.6, tier)
                self.assertTrue(0 < y < 2.4, tier)
                self.assertAlmostEqual(crossed, s.goal, delta=.1, msg=tier)

    def test_a_miss_stays_out(self):
        for seed in range(4):
            _, ball = self.script(goals.off_target, seed)
            self.assertGreaterEqual(min(ball.at(t / 100)[2] for t in range(300)), 0)

    def test_opponents_wear_a_different_colour(self):
        for shirt, _ in style.kits.values():
            for seed in range(20):
                other = goals.opponents(shirt, random.Random(seed))
                self.assertGreater(goals.distance(style.kits[other][0], shirt), 300)


class Sounds(unittest.TestCase):
    def length(self, name):
        with wave.open(str(sounds.FOLDER / (name + '.wav'))) as clip:
            return clip.getnframes() / clip.getframerate()

    def test_every_sound_is_there(self):
        for tier in goals.SCENES:
            self.length('build-' + sounds.slug(tier))
            self.length('goal-' + sounds.slug(tier) if tier else 'miss')
        for name in ('kick-off', 'countdown', 'groan', 'hat-trick', 'full-time'):
            self.length(name)

    def test_the_journey_sound_fits_the_animation(self):
        self.assertAlmostEqual(self.length('journey'), journey.LENGTH, places=1)

    def test_a_shot_is_cheered_once(self):
        game = mock.Mock(cheer='goal-worldie')
        interface.Game.land(game)
        interface.Game.land(game)
        game.sound.play.assert_called_once_with('goal-worldie')


class Journey(unittest.TestCase):
    def test_the_fan_never_jumps_or_turns_back(self):
        path = [journey.fan_at(i / 100) for i in range(int(journey.LENGTH * 100))]
        steps = [b - a for a, b in zip(path, path[1:])]
        self.assertGreaterEqual(min(steps), 0)
        self.assertLess(max(steps), 15)
        self.assertEqual(path[-1], journey.TERRACE + 82)


if __name__ == '__main__':
    unittest.main()
