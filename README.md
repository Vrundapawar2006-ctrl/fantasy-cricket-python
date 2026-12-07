# Fantasy Cricket – Python Project

A beginner-friendly desktop Fantasy Cricket team builder made with **Python, Tkinter and SQLite**.
It follows the uploaded project statement and the rubric shared in the chat.

## Features
- Create a new fantasy team and enter a team name.
- Select BAT, BOWL, AR and WK categories using radio buttons.
- Player list is loaded from the SQLite database based on the selected category.
- Add and remove players using buttons or double-click.
- 1000-point budget, maximum 11 players, and category limits:
  - BAT: 4, BOWL: 3, AR: 3, WK: 1
- Validation pop-ups for missing selection, team limit, category limit and budget.
- Save and open teams from the database.
- Evaluate a saved/current team against a sample match and view each player's points.
- Four database tables: `players`, `matches`, `stats`, `teams`.

## Requirements
- Python 3.10 or newer (recommended).
- VS Code.
- No external Python packages are required. Tkinter and SQLite are included with most Python installations.

## Run in VS Code (Windows)
1. Extract `Fantasy_Cricket_Project.zip`.
2. Open VS Code → **File → Open Folder** → select `Fantasy_Cricket_Project`.
3. Open **Terminal → New Terminal**.
4. Check Python:
   ```bash
   py --version
   ```
   If `py` is not recognized, try `python --version`.
5. Run:
   ```bash
   py main.py
   ```
   Or:
   ```bash
   python main.py
   ```
6. The database file `fantasy_cricket.db` is created automatically the first time the application runs.
7. Click **Manage Teams → New Team**, enter a team name, choose a category and add players.
8. Click **Save Team**. Use **Manage Teams → Open Team** to reopen a saved team.
9. Click **Evaluate Score**, select a match and calculate the score.

## Project folder structure
```text
Fantasy_Cricket_Project/
│
├── main.py                 # Tkinter user interface and application flow
├── database.py             # SQLite connection, four tables and sample data
├── scoring.py              # Fantasy points calculation
├── fantasy_cricket.db       # Created automatically on first run
├── requirements.txt
├── README.md
├── .gitignore
├── sql/
│   └── schema.sql           # Database table definitions
└── tests/
    └── test_scoring.py      # Small scoring test
```

## Scoring rules
The calculation uses the sample rules in the project statement:
- Batting: 1 point for every 2 runs; +5 for 50–99; +10 for 100+; strike-rate bonus; 1 per four; 2 per six.
- Bowling: 10 per wicket; additional 5 for 3–4 wickets; additional 10 for 5+ wickets; economy-rate bonus.
- Fielding: 10 per catch, stumping or run out.

**Implementation note:** The `bowled` field stores balls bowled. Economy rate is calculated using `bowled / 6` overs. The project statement's sample rules are used; this is a classroom demonstration, not a live cricket scoring service.

## Database design
The shared rubric asks for four tables. The project uses:
1. `players`: player name, category and selection value.
2. `matches`: match names.
3. `stats`: each player's performance in a match.
4. `teams`: saved team name, selected players and points used.

The uploaded PDF itself describes `match`, `stats`, and `teams`; the extra `players` master table supports category-based player selection and meets the four-table rubric.

## Push project to Git and GitHub
First install Git for Windows if the `git` command is not recognized.

Open the project folder in VS Code. In the terminal, run these commands one by one:

```bash
git init
git add .
git commit -m "Initial Fantasy Cricket project"
git branch -M main
```

Then:
1. Sign in to https://github.com.
2. Click **New repository**.
3. Repository name: `fantasy-cricket-python`.
4. Choose Public or Private. Do not initialize it with a README (this project already has one).
5. Copy the repository HTTPS URL shown by GitHub.

Run the following, replacing the URL with your own repository URL:

```bash
git remote add origin https://github.com/YOUR-USERNAME/fantasy-cricket-python.git
git push -u origin main
```

For later changes:

```bash
git add .
git commit -m "Describe your changes"
git push
```

## Common problems
- **`python` or `py` not recognized:** install Python from https://www.python.org/downloads/ and tick **Add Python to PATH** during installation. Restart VS Code.
- **No window appears / Tcl-Tk error:** reinstall Python from python.org and ensure Tcl/Tk support is selected.
- **`git` not recognized:** install Git from https://git-scm.com/downloads and restart VS Code.
- **Database reset:** close the app and delete `fantasy_cricket.db`; it will be recreated with sample data next time. This also deletes saved teams.

## Before submission
- Run the app and test add/remove, all category limits, budget validation, save/open and score calculation.
- Include the `.py` files, README and database file if your instructor asks for it. The database is generated automatically.
- Do not upload your virtual environment (`.venv`) or Python cache folders.
