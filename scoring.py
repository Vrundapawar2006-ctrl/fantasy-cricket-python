"""Fantasy points calculation based on the rules in the project statement."""

def calculate_player_score(row):
    points = 0

    # Batting points
    runs = row["scored"]
    balls = row["faced"]
    points += runs // 2
    if runs >= 100:
        points += 10
    elif runs >= 50:
        points += 5

    strike_rate = (runs / balls * 100) if balls else 0
    if 80 <= strike_rate <= 100:
        points += 2
    elif strike_rate > 100:
        points += 4

    points += row["fours"] * 1
    points += row["sixes"] * 2

    # Bowling points. 'bowled' is stored as balls bowled.
    wickets = row["wkts"]
    points += wickets * 10
    if wickets >= 5:
        points += 10
    elif wickets >= 3:
        points += 5

    overs = row["bowled"] / 6
    economy = (row["given"] / overs) if overs else 0
    if overs:
        if 2 <= economy < 3.5:
            points += 7
        elif 3.5 <= economy <= 4.5:
            points += 4
        elif economy < 2:
            points += 10

    # Fielding points
    points += (row["catches"] + row["stumping"] + row["run_out"]) * 10
    return points

def calculate_team_score(rows):
    return sum(calculate_player_score(row) for row in rows)
