"""Database setup and queries for Fantasy Cricket."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("fantasy_cricket.db")

PLAYERS = [
    ("Virat Kohli", "BAT", 120),
    ("Yuvraj Singh", "BAT", 100),
    ("Ajinkya Rahane", "BAT", 100),
    ("Shikhar Dhawan", "BAT", 85),
    ("M.S. Dhoni", "BAT", 75),
    ("Rohit Sharma", "BAT", 85),
    ("Hardik Pandya", "AR", 75),
    ("Ravindra Jadeja", "AR", 85),
    ("Ravichandran Ashwin", "AR", 100),
    ("Axar Patel", "BOWL", 100),
    ("Jasprit Bumrah", "BOWL", 60),
    ("Umesh Yadav", "BOWL", 110),
    ("Bhuvneshwar Kumar", "BOWL", 75),
    ("Dinesh Karthik", "WK", 75),
]

# Sample match performances. Values are realistic demonstration data, not live scores.
MATCH_PERFORMANCES = {
    "Match 1": [
        ("Virat Kohli",102,98,8,2,0,0,0,0,0,0,0),
        ("Yuvraj Singh",12,20,1,0,48,0,48,3,1,0,0),
        ("Ajinkya Rahane",49,75,3,0,0,0,0,0,1,0,0),
        ("Shikhar Dhawan",32,35,4,0,0,0,0,0,0,0,0),
        ("M.S. Dhoni",56,45,3,1,0,0,0,0,2,0,0),
        ("Rohit Sharma",46,65,5,1,0,0,0,0,0,0,0),
        ("Hardik Pandya",42,36,3,3,30,0,30,2,0,1,0),
        ("Ravindra Jadeja",18,10,1,1,60,2,60,2,0,1,0),
        ("Ravichandran Ashwin",23,42,3,0,60,2,45,2,0,0,0),
        ("Axar Patel",8,4,0,1,48,2,35,2,0,0,0),
        ("Jasprit Bumrah",0,0,0,0,60,2,49,3,0,0,0),
        ("Umesh Yadav",0,0,0,0,54,0,50,1,0,0,0),
        ("Bhuvneshwar Kumar",15,12,2,0,60,1,46,2,0,1,0),
        ("Dinesh Karthik",29,42,3,0,0,0,0,0,2,1,1),
    ],
    "Match 2": [
        ("Virat Kohli",58,42,6,1,0,0,0,0,1,0,0),
        ("Yuvraj Singh",76,52,5,3,24,0,24,1,0,0,0),
        ("Ajinkya Rahane",21,24,2,0,0,0,0,0,0,0,0),
        ("Shikhar Dhawan",88,60,9,2,0,0,0,0,0,0,0),
        ("M.S. Dhoni",14,11,1,0,0,0,0,0,1,0,0),
        ("Rohit Sharma",101,63,8,4,0,0,0,0,0,0,0),
        ("Hardik Pandya",25,14,1,2,24,0,24,1,1,0,0),
        ("Ravindra Jadeja",35,28,2,1,48,1,42,3,0,0,0),
        ("Ravichandran Ashwin",7,9,0,0,48,0,40,1,0,0,0),
        ("Axar Patel",16,10,1,1,24,0,22,1,1,0,0),
        ("Jasprit Bumrah",0,0,0,0,48,1,30,4,0,0,0),
        ("Umesh Yadav",3,2,0,0,36,0,40,1,0,0,0),
        ("Bhuvneshwar Kumar",9,5,0,1,48,2,28,2,0,0,0),
        ("Dinesh Karthik",40,22,3,2,0,0,0,0,2,0,0),
    ],
}

def connect():
    """Open a database connection with foreign-key checks enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    """Create the four rubric tables and insert sample data only once."""
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            player_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL CHECK(category IN ('BAT','BOWL','AR','WK')),
            value INTEGER NOT NULL CHECK(value > 0)
        );
        CREATE TABLE IF NOT EXISTS matches (
            match_id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS stats (
            stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            match_id INTEGER NOT NULL,
            scored INTEGER NOT NULL DEFAULT 0 CHECK(scored >= 0),
            faced INTEGER NOT NULL DEFAULT 0 CHECK(faced >= 0),
            fours INTEGER NOT NULL DEFAULT 0 CHECK(fours >= 0),
            sixes INTEGER NOT NULL DEFAULT 0 CHECK(sixes >= 0),
            bowled INTEGER NOT NULL DEFAULT 0 CHECK(bowled >= 0),
            maiden INTEGER NOT NULL DEFAULT 0 CHECK(maiden >= 0),
            given INTEGER NOT NULL DEFAULT 0 CHECK(given >= 0),
            wkts INTEGER NOT NULL DEFAULT 0 CHECK(wkts >= 0),
            catches INTEGER NOT NULL DEFAULT 0 CHECK(catches >= 0),
            stumping INTEGER NOT NULL DEFAULT 0 CHECK(stumping >= 0),
            run_out INTEGER NOT NULL DEFAULT 0 CHECK(run_out >= 0),
            UNIQUE(player_id, match_id),
            FOREIGN KEY(player_id) REFERENCES players(player_id),
            FOREIGN KEY(match_id) REFERENCES matches(match_id)
        );
        CREATE TABLE IF NOT EXISTS teams (
            team_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            players TEXT NOT NULL,
            value INTEGER NOT NULL CHECK(value >= 0)
        );
        """)
        if conn.execute("SELECT COUNT(*) FROM players").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO players(name, category, value) VALUES (?, ?, ?)", PLAYERS
            )
        if conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0] == 0:
            conn.executemany("INSERT INTO matches(match_name) VALUES (?)",
                             [(name,) for name in MATCH_PERFORMANCES])
        if conn.execute("SELECT COUNT(*) FROM stats").fetchone()[0] == 0:
            match_ids = {r["match_name"]: r["match_id"]
                         for r in conn.execute("SELECT match_id, match_name FROM matches")}
            player_ids = {r["name"]: r["player_id"]
                          for r in conn.execute("SELECT player_id, name FROM players")}
            for match_name, rows in MATCH_PERFORMANCES.items():
                for row in rows:
                    player_name, *values = row
                    conn.execute("""
                        INSERT INTO stats(player_id, match_id, scored, faced, fours, sixes,
                            bowled, maiden, given, wkts, catches, stumping, run_out)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (player_ids[player_name], match_ids[match_name], *values))

def get_players(category):
    with connect() as conn:
        return conn.execute(
            "SELECT name, category, value FROM players WHERE category=? ORDER BY name",
            (category,)
        ).fetchall()

def get_all_teams():
    with connect() as conn:
        return conn.execute("SELECT name, players, value FROM teams ORDER BY name").fetchall()

def save_team(name, player_names, value):
    with connect() as conn:
        conn.execute("""
            INSERT INTO teams(name, players, value) VALUES (?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET players=excluded.players, value=excluded.value
        """, (name, "|".join(player_names), value))

def get_team(name):
    with connect() as conn:
        return conn.execute("SELECT name, players, value FROM teams WHERE name=?",
                            (name,)).fetchone()

def get_matches():
    with connect() as conn:
        return [r["match_name"] for r in conn.execute(
            "SELECT match_name FROM matches ORDER BY match_id")]

def get_match_stats(player_names, match_name):
    if not player_names:
        return []
    placeholders = ",".join("?" for _ in player_names)
    with connect() as conn:
        return conn.execute(f"""
            SELECT p.name, s.scored, s.faced, s.fours, s.sixes, s.bowled,
                   s.maiden, s.given, s.wkts, s.catches, s.stumping, s.run_out
            FROM stats s
            JOIN players p ON p.player_id=s.player_id
            JOIN matches m ON m.match_id=s.match_id
            WHERE p.name IN ({placeholders}) AND m.match_name=?
            ORDER BY p.name
        """, (*player_names, match_name)).fetchall()
