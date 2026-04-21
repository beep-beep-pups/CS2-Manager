import json
import os

SAVE_FILE = "save.json"

def save_game(season, tournament_idx, user_team_name, ratings, tournaments_results, current_tournament_state):
    """
    Сохраняет текущее состояние карьеры в JSON-файл.
    current_tournament_state можно не использовать (None), так как состояние турнира
    можно восстановить по индексу и рейтингам.
    """
    data = {
        "season": season,
        "tournament_idx": tournament_idx,
        "user_team_name": user_team_name,
        "ratings": ratings,
        "tournaments_results": tournaments_results
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        return False

def load_game():
    """Загружает сохранение, возвращает словарь или None."""
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Ошибка загрузки: {e}")
        return None