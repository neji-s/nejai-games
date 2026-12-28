"""Checks that the web version in docs asks and marks the same questions as the desktop game."""
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'tools')]
import build_web
from awaydays import rules, sounds

DOCS = ROOT / 'docs'
MARK = """
import fs from 'fs';
import { pathToFileURL } from 'url';
const [, , code, data] = process.argv, { Rules } = await import(pathToFileURL(code));
const rules = new Rules(JSON.parse(fs.readFileSync(data))), { tries, typos } = JSON.parse(fs.readFileSync(0));
console.log(JSON.stringify([tries.map(([i, typed]) => rules.match(typed, rules.questions[i])?.name ?? null),
  typos.map(([typed, kind]) => rules.suggest(typed, kind))]));
"""


class Web(unittest.TestCase):
    def test_the_data_is_up_to_date(self):
        same = DOCS.joinpath('data.json').read_text(encoding='utf-8') == build_web.text()
        self.assertTrue(same, 'Run python3 tools/build_web.py')

    def test_every_file_is_there(self):
        for clip in sounds.FOLDER.glob('*.wav'):
            self.assertTrue((DOCS / 'sounds' / (clip.stem + '.mp3')).is_file(), clip.stem)
        page = DOCS.joinpath('index.html').read_text(encoding='utf-8')
        for name in re.findall(r'(?:href|src)="([^":]+)"', page) + ['share.png', '.nojekyll']:
            self.assertTrue((DOCS / name).is_file(), name)

    @unittest.skipUnless(shutil.which('node'), 'needs Node.js')
    def test_answers_are_marked_the_same(self):
        rng, tries, wanted, typos, meant = random.Random(5), [], [], [], []
        for i, q in enumerate(q for group in rules.bank.values() for q in group):
            for n in rng.sample(list(q.answers), min(6, len(q.answers))):
                words = n.split()
                for typed in (n.upper(), words[-1], words[0], rng.choice(list(rules.SAME)) + ' ' + words[-1], rng.choice(list(rules.aliases))):
                    at = rng.randrange(len(typed) + 1)
                    slip = typed[:at] + rng.choice('aeinrst') + typed[at + rng.randrange(2):]
                    tries.append([i, typed])
                    wanted.append(rules.match(typed, q.answers, q.kind))
                    if rng.random() < .04:
                        typos.append([slip, q.kind])
                        meant.append(rules.suggest(slip, q.kind))
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / 'mark.mjs'
            script.write_text(MARK, encoding='utf-8')
            # A copy, because Node only treats .mjs files as modules by default.
            code = Path(folder) / 'rules.mjs'
            shutil.copy(DOCS / 'js' / 'rules.js', code)
            run = subprocess.run(['node', str(script), str(code), str(DOCS / 'data.json')], input=json.dumps({'tries': tries, 'typos': typos}),
                                 capture_output=True, encoding='utf-8', check=True)
        found, offered = json.loads(run.stdout)
        self.assertEqual(found, wanted)
        self.assertEqual(offered, meant)


if __name__ == '__main__':
    unittest.main()
