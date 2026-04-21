import random
from modules.rating import update_elo_asymmetric

def get_team_skill(team):
    """Возвращает общий скилл команды (рассчитывается заранее)"""
    return team["team_skill"]

def simulate_match(team1, team2, bo3=True, bo5=False):
    """
    Симуляция матча между двумя командами (словари из teams.json).
    bo3 = True для матчей до 2 побед, bo5 = True для финала до 3 побед.
    Возвращает имя победителя.
    """
    skill1 = get_team_skill(team1)
    skill2 = get_team_skill(team2)
    # Вероятность победы team1
    prob = 0.5 + (skill1 - skill2) / 200.0
    prob = max(0.05, min(0.95, prob))
    wins_needed = 3 if bo5 else 2
    wins1, wins2 = 0, 0
    while wins1 < wins_needed and wins2 < wins_needed:
        if random.random() < prob:
            wins1 += 1
        else:
            wins2 += 1
    return team1["name"] if wins1 > wins2 else team2["name"]

def play_match_and_update_rating(team1, team2, bo3=True, bo5=False, ratings=None, ranks=None):
    """
    Проводит матч, обновляет рейтинги команд (если переданы словари ratings и ranks).
    Возвращает имя победителя.
    """
    winner_name = simulate_match(team1, team2, bo3, bo5)
    loser_name = team2["name"] if winner_name == team1["name"] else team1["name"]
    if ratings is not None and ranks is not None:
        total_teams = len(ratings)
        winner_rank = ranks[winner_name]
        loser_rank = ranks[loser_name]
        new_winner_rating, new_loser_rating = update_elo_asymmetric(
            ratings[winner_name], ratings[loser_name],
            winner_rank, loser_rank, total_teams
        )
        ratings[winner_name] = new_winner_rating
        ratings[loser_name] = new_loser_rating
    return winner_name