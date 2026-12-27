# NejAI Games

## Away Days

A Premier League trivia game for the desktop. Each match has five clues, such as **Name anyone who played for Arsenal in 2003/04**. The more obscure your answer, the more points it earns and the better the goal you see. Surnames work, and accents are optional.

### Run the game

Clone this repository, or select **Code** then **Download ZIP** on GitHub and unzip it. Downloading `away_days.py` alone is not enough, because it needs the `awaydays` folder beside it. You need Python 3 with Tkinter and nothing else. The questions, sounds and illustrations are included, so you can play offline.

From the folder containing the game, run the following command on macOS or Linux.

```sh
python3 away_days.py
```

On Windows, use `py away_days.py`. In VS Code, open the folder, then open `away_days.py` and select **Run Python File**.

### Choose a match

- **Daily** has the same five clues for everyone that day. You get one go, and the result can be compared with friends.
- **Mixed** draws from more than 600 clues about players and managers: seasons, countries, career totals, first names, red cards and more.
- **Two clubs** asks for someone who played or scored for both clubs in every clue.

Any club named in a clue is one of the Big Six: Arsenal, Chelsea, Liverpool, Man City, Man United or Spurs. Other clues cover the whole league, so any player can be an answer.

You get 20 seconds a clue. Mixed and Two clubs can also be played untimed. Three correct answers in a row earn a 30-point bonus. Select **Copy result** at full time to paste your score into a message.

| Points | Tier |
| --- | --- |
| 100 | Only the away end knows |
| 85 | Puskas worthy |
| 60 | Worldie |
| 30 | Solid finish |
| 10 | Tap-in |

Each tier plays its own goal. A worldie recreates Gerrard's equaliser in the 2006 FA Cup final, and Puskas worthy recreates Maradona's run against England in 1986. Both are approximate. Press Enter or click to skip a goal.

Points estimate how hard a player is to think of, from their games, goals, assists, clubs and how recently they played. Managers are ranked by the games they took charge of. Points don't measure what other people answer. If a surname fits several valid answers, you get the least famous one.

The game keeps recent clues in `.away_days_history.json` and today's daily result in `.away_days_daily.json`, both beside the script and ignored by Git.

### Match sounds

A whistle starts the game and a double whistle ends it. Correct answers trigger a cheer, with a longer celebration for a hat-trick. A short sound marks a miss, pass or timeout.

Click **Sound on** or **Sound off** to toggle effects for this session. The clips are included with the game. Playback uses `afplay` on macOS, `winsound` on Windows, or `paplay` or `aplay` on Linux. The quiz can run silently without a player.

### Football data

Player, manager and club facts cover the Premier League from 1992/93 to 2025/26 and come from [PL-History-Dashboard](https://github.com/ethankaufman/PL-History-Dashboard). Four Big Six caretakers missing from that source were added by hand: Freddie Ljungberg, Graham Rix, Steve Holland and Darren Fletcher. Some short caretaker spells at other clubs are still missing. Award winners come from [Premier League awards](https://www.premierleague.com/en/awards), up to 2024/25.

`tools/build_players.py` rebuilds the facts and points from a clone of the source and lists any differences. It only changes the game if you add `--write`.

```sh
git clone https://github.com/ethankaufman/PL-History-Dashboard
python3 tools/build_players.py PL-History-Dashboard
```

### Files

| Path | Contents |
| --- | --- |
| `away_days.py` | Starts the game |
| `awaydays/interface.py`, `awaydays/style.py` | Screens, match flow and colours |
| `awaydays/goals.py` | The goal played for each tier |
| `awaydays/stage.py` | The 3D pitch, players, crowd and camera |
| `awaydays/rules.py` | Answer matching, points, question selection and the daily match |
| `awaydays/sounds.py`, `awaydays/sound_clips.py` | Sound playback and the clips |
| `awaydays/question_data.py` | Builds the clues from the facts |
| `awaydays/data/` | Players, managers, clubs and award winners as JSON |
| `tools/build_players.py` | Rebuilds the facts and compares them with the game |

### Run the tests

The tests don't open a window.

```sh
python3 -m unittest discover -s tests
```
