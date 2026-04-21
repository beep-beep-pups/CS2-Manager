START_RATING = 1200

def expected_score(rating_a, rating_b):
    return 1.0 / (1.  + 10.0 ** ((rating_b - rating_a) / 400.0))

def update_elo(rating_winner, rating_loser, k=32):
    exp_win = expected_score(rating_winner, rating_loser)
    exp_lose = expected_score(rating_loser, rating_winner)
    new_win = rating_winner + k * (1 - exp_win)
    new_lose = rating_loser + k * (0 - exp_lose)
    return int(new_win), int(new_lose)

def update_elo_asymmetric(rating_winner, rating_loser, winner_rank, loser_rank, total_teams):
    """
    winner_rank, loser_rank: 1 = лучший, total_teams = худший
    """
    rank_diff = (loser_rank - winner_rank) / total_teams
    k = 32 * (1 + rank_diff)
    k = max(16, min(64, k))
    return update_elo(rating_winner, rating_loser, k)