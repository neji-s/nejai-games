"""Export the clues, points, daily matches and sounds to the web version in docs.

Run this after changing the questions, the rules, the club colours or the sounds:

    python3 tools/build_web.py

Sounds need ffmpeg. Without it, or with --data, only docs/data.json is written.
"""
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from awaydays import rules, style
from awaydays.goals import COLOURS
from awaydays.sounds import FOLDER

DOCS=Path(__file__).resolve().parent.parent/'docs'
DAYS=1500  # Just over four years of daily matches.


def export():
    """Everything the web version needs to ask and mark the same questions as the desktop game."""
    questions=[q for group in rules.bank.values() for q in group]
    place={q.prompt:i for i,q in enumerate(questions)}
    names={kind:{} for kind in rules.scores}
    known=[('player',p['name']) for p in rules.players]
    for kind,n in [*((q.kind,n) for q in questions for n in q.answers),*known]:
        names[kind].setdefault(n,len(names[kind]))
    details={}
    return {
        'tiers':[[least,name,COLOURS[name]] for least,name in rules.TIERS],
        'weights':{c:rules.WEIGHTS[c] for c in rules.bank},
        'kits':style.kits,'scarves':style.SCARVES,
        'aliases':rules.aliases,'same':rules.SAME,
        'names':{kind:[[n,rules.points(n,kind)] for n in group] for kind,group in names.items()},
        'questions':[[q.category,q.prompt,q.title,q.clubs[0] if q.clubs else '',q.kind,
                      [names[q.kind][n] for n in q.answers],
                      [details.setdefault(d,len(details)) for d in q.answers.values()]] for q in questions],
        'details':list(details),
        'firstDaily':rules.FIRST_DAILY.isoformat(),
        # In playing order. The desktop game takes its questions from the end.
        'daily':[[place[q.prompt] for q in reversed(rules.questions('daily',rules.FIRST_DAILY+datetime.timedelta(i)))]
                 for i in range(DAYS)],
    }


def text():
    return json.dumps(export(),ensure_ascii=False,separators=(',',':'))


if __name__=='__main__':
    DOCS.joinpath('data.json').write_text(text(),encoding='utf-8')
    if '--data' not in sys.argv:
        if not shutil.which('ffmpeg'):
            raise SystemExit('Wrote data.json. Install ffmpeg to convert the sounds as well.')
        for clip in sorted(FOLDER.glob('*.wav')):
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(clip),'-b:a','72k',str(DOCS/'sounds'/(clip.stem+'.mp3'))],check=True)
