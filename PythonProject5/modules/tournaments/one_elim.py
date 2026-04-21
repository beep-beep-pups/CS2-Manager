import random
from modules.match_sim import play_match_and_update_rating
from .base import Tournament

class OneElimination(Tournament):
    def __init__(self, name, teams_list):
        self.name = name
        self.teams = teams_list[:16]  # 16 команд
        self.matches = []  # список сыгранных матчей для лога
        # Структура сетки: список раундов, каждый раунд - список матчей (team1, team2, winner)
        # Раунды: 0 - 1/8, 1 - 1/4, 2 - 1/2, 3 - финал
        self.bracket = self._create_initial_bracket()
        self.finished = False
        self.winner = None

    def _create_initial_bracket(self):
        round0 = []
        for i in range(0, 16, 2):
            round0.append([self.teams[i], self.teams[i+1], None])
        return [round0, [], [], []]

    def get_next_match_for_team(self, team_name):
        for r in range(len(self.bracket)):
            for idx, match in enumerate(self.bracket[r]):
                if match[2] is None and (match[0] == team_name or match[1] == team_name):
                    return match[0], match[1], r<3, r==3  # (t1, t2, bo3, bo5)
        return None

    def play_match(self, match, winner_name):
        # match - это (team1_name, team2_name, round, idx)
        t1, t2, r, idx = match
        # Находим в сетке
        self.bracket[r][idx][2] = winner_name
        self.matches.append(f"{t1} vs {t2} -> {winner_name}")
        # Продвигаем победителя
        if r < 3:
            next_r = r + 1
            next_idx = idx // 2
            # Убедимся, что список следующего раунда достаточной длины
            while len(self.bracket[next_r]) <= next_idx:
                self.bracket[next_r].append([None, None, None])
            # Если первый слот матча пуст - ставим туда, иначе второй
            if self.bracket[next_r][next_idx][0] is None:
                self.bracket[next_r][next_idx][0] = winner_name
            else:
                self.bracket[next_r][next_idx][1] = winner_name
        # Проверка на завершение
        if r == 3:
            self.finished = True
            self.winner = winner_name

    def is_finished(self):
        return self.finished

    def get_winner(self):
        return self.winner

    def get_matches_log(self):
        return self.matches

    def simulate_all_matches(self, ratings, ranks):
        # Симулируем все матчи последовательно
        while not self.is_finished():
            # Находим любой несыгранный матч
            for r in range(len(self.bracket)):
                for idx, match in enumerate(self.bracket[r]):
                    if match[2] is None and match[0] is not None and match[1] is not None:
                        t1 = next(t for t in self.teams if t["name"] == match[0])
                        t2 = next(t for t in self.teams if t["name"] == match[1])
                        bo3 = (r < 3)
                        bo5 = (r == 3)
                        winner_name = play_match_and_update_rating(t1, t2, bo3, bo5, ratings, ranks)
                        self.play_match((match[0], match[1], r, idx), winner_name)
                        break
        return self.winner

    def get_current_status(self):
        lines = [f"Турнир: {self.name} (One Elimination)"]
        lines.append("Сетка:")
        round_names = ["1/8 финала", "1/4 финала", "1/2 финала", "Финал"]
        for r, name in enumerate(round_names):
            lines.append(f"  {name}:")
            for idx, match in enumerate(self.bracket[r]):
                t1 = match[0] if match[0] else "?"
                t2 = match[1] if match[1] else "?"
                winner = match[2] if match[2] else "?"
                lines.append(f"    {t1} vs {t2} -> {winner}")
        return "\n".join(lines)