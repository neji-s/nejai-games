# NejAI Games

## Away Days

A five-round Premier League trivia game for the desktop. Type a player, manager or club name and press Enter. Surnames work, and accents are optional.

### Run the game

Clone this repository, or select **Code** then **Download ZIP** on GitHub and unzip it. Downloading `away_days.py` alone is not enough, because it needs the `awaydays` folder beside it. You need Python 3 with Tkinter and nothing else. The questions, sounds and illustrations are included, so you can play offline.

From the folder containing the game, run the following command on macOS or Linux.

```sh
python3 away_days.py
```

On Windows, use `py away_days.py`. In VS Code, open the folder, then open `away_days.py` and select **Run Python File**.

### Choose a mode

- **Mixed quiz** combines Big Six club connections with questions about goals, assists, appearances, awards and league finishes.
- **Played for both** challenges you to name players who appeared for both clubs in each of five Big Six pairings. Premier League loan appearances count.

Play with 20 seconds per question or choose **Play untimed**. Correct answers earn 10–80 points based on how many questions accept that answer. Three correct answers in a row earn a 30-point bonus.

The game remembers recent questions in `.away_days_history.json` beside the script. This local file is ignored by Git.

Select **Copy result** at full time to paste your score into a message.

### Match sounds

A whistle starts the game and a double whistle ends it. Correct answers trigger a cheer, with a longer celebration for a hat-trick. A short sound marks a miss, pass or timeout.

Click **Sound on** or **Sound off** to toggle effects for this session. The clips are included with the game. Playback uses `afplay` on macOS, `winsound` on Windows, or `paplay` or `aplay` on Linux. The quiz can run silently without a player.

### Football data

The game uses [Premier League match records](https://github.com/ethankaufman/PL-History-Dashboard), [RSSSF historical tables](https://www.rsssf.org/tablese/engchamp.html) and [Premier League awards](https://www.premierleague.com/en/awards). Each clue displays the relevant period.

`tools/generate_questions.py` rebuilds `awaydays/data/questions.json` from a clone of the match records and lists any differences. It never changes the game data. The original generator wasn't kept, so this one was reconstructed from the questions. League tables and award winners were entered by hand and are not generated.

```sh
git clone https://github.com/ethankaufman/PL-History-Dashboard
python3 tools/generate_questions.py PL-History-Dashboard
```

### Files

| Path | Contents |
| --- | --- |
| `away_days.py` | Starts the game |
| `awaydays/interface.py` | Window, drawing and match flow |
| `awaydays/rules.py` | Answer matching, points, question selection and history |
| `awaydays/sounds.py`, `awaydays/sound_clips.py` | Sound playback and the clips |
| `awaydays/question_data.py` | Loads the questions |
| `awaydays/data/` | Questions, league tables and award winners as JSON |
| `tools/generate_questions.py` | Rebuilds the questions and compares them with the game |

### Run the tests

The tests don't open a window.

```sh
python3 -m unittest discover -s tests
```
