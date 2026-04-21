import random
from modules.match_sim import play_match_and_update_rating
from .base import Tournament

class SwissSystem(Tournament):
    def __init__(self, name, teams_list):
        self.name = name
        self.teams = teams_list[:16]  # 16 команд
        self.matches = []  # лог матчей
        self.records = {team["name"]: 0 for team in self.teams}  # победы
        self.current_round = 0
        self.max_rounds = 5
        self.round_matches = []  # список матчей в текущем раунде: [(team1, team2, played, winner), ...]
        self.playoff_bracket = None
        self.finished = False
        self.winner = None
        self._generate_next_round()

    def _generate_next_round(self):
        """Генерирует пары для следующего раунда швейцарки на основе текущих побед"""
        if self.current_round >= self.max_rounds:
            self._start_playoffs()
            return
        # Группируем команды по количеству побед
        groups = {}
        for team in self.teams:
            wins = self.records[team["name"]]
            groups.setdefault(wins, []).append(team["name"])
        # Случайное pairing внутри групп
        matches = []
        used = set()
        for wins, teams_in_group in groups.items():
            # Перемешиваем
            shuffled = teams_in_group.copy()
            random.shuffle(shuffled)
            for i in range(0, len(shuffled) - 1, 2):
                t1, t2 = shuffled[i], shuffled[i+1]
                matches.append([t1, t2, False, None])
                used.add(t1)
                used.add(t2)
            # Если остался один, он получит bye (автопобеда)
            if len(shuffled) % 2 == 1:
                leftover = shuffled[-1]
                # Ищем соперника из другой группы с таким же количеством побед (невозможно) - даём bye
                matches.append([leftover, None, True, leftover])  # autowin
                self.records[leftover] += 1
                self.matches.append(f"{leftover} получил bye (автопобеда)")
        # Если остались неспаренные команды (обычно не бывает), спариваем случайно
        remaining = [t for t in self.teams if t["name"] not in used]
        for i in range(0, len(remaining) - 1, 2):
            matches.append([remaining[i], remaining[i+1], False, None])
        self.round_matches = matches

    def _start_playoffs(self):
        """Формирует плей-офф из 8 команд: 2 команды с 3-0, 3 команды с 3-1, 3 команды с 3-2"""
        # Сортировка по победам, затем по рейтингу (позже добавим)
        sorted_teams = sorted(self.teams, key=lambda t: (-self.records[t["name"]], -t["team_skill"]))
        top2 = [t["name"] for t in sorted_teams[:2]]  # 3-0
        next3 = [t["name"] for t in sorted_teams[2:5]]  # 3-1
        last3 = [t["name"] for t in sorted_teams[5:8]]  # 3-2
        # Сетка: 1/4 финала: 3-2 против 3-1 (3 матча), затем полуфиналы с 3-0
        # Но для простоты сделаем стандартную сетку:
        # QF1: 3-0_1 vs 3-2_2, QF2: 3-0_2 vs 3-2_1, QF3: 3-1_1 vs 3-1_2, QF4: 3-1_3 vs 3-2_3?
        # По правилам CS: 3-0 команды идут в полуфинал, остальные 6 играют четвертьфиналы.
        # Упростим: 2 команды 3-0 попадают напрямую в полуфинал. Остальные 6 играют QF:
        #   QF1: 3-1_1 vs 3-2_2, QF2: 3-1_2 vs 3-2_1, QF3: 3-1_3 vs 3-2_3.
        # Победители QF встречаются в полуфиналах с 3-0 командами.
        # Потом финал.
        self.playoff_bracket = {
            "qf": [
                [next3[0], last3[1], None],
                [next3[1], last3[0], None],
                [next3[2], last3[2], None]
            ],
            "sf": [
                [top2[0], None, None],
                [top2[1], None, None]
            ],
            "final": [None, None, None]
        }

    def get_next_match_for_team(self, team_name):
        # Сначала проверяем швейцарские раунды
        if self.current_round < self.max_rounds:
            for match in self.round_matches:
                if match[2] is False and (match[0] == team_name or match[1] == team_name):
                    # (team1, team2, bo3, bo5) - в швейцарке все матчи BO3
                    return match[0], match[1], True, False
        else:
            # Плей-офф
            if self.playoff_bracket:
                # Проверяем QF
                for i, m in enumerate(self.playoff_bracket["qf"]):
                    if m[2] is None and (m[0] == team_name or m[1] == team_name):
                        return m[0], m[1], True, False
                for i, m in enumerate(self.playoff_bracket["sf"]):
                    if m[2] is None and (m[0] == team_name or m[1] == team_name):
                        return m[0], m[1], True, False
                if self.playoff_bracket["final"][2] is None and (self.playoff_bracket["final"][0] == team_name or self.playoff_bracket["final"][1] == team_name):
                    return self.playoff_bracket["final"][0], self.playoff_bracket["final"][1], False, True
        return None

    def play_match(self, match, winner_name):
        # match - (team1, team2, bo3, bo5)
        t1, t2, bo3, bo5 = match
        if self.current_round < self.max_rounds:
            # Ищем матч в round_matches
            for m in self.round_matches:
                if m[2] is False and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                    m[2] = True
                    m[3] = winner_name
                    self.matches.append(f"{t1} vs {t2} -> {winner_name}")
                    self.records[winner_name] += 1
                    break
            # Проверяем, все ли матчи сыграны
            all_played = all(m[2] for m in self.round_matches)
            if all_played:
                self.current_round += 1
                if self.current_round < self.max_rounds:
                    self._generate_next_round()
                else:
                    self._start_playoffs()
        else:
            # Плей-офф
            updated = False
            for i, m in enumerate(self.playoff_bracket["qf"]):
                if m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                    m[2] = winner_name
                    self.matches.append(f"QF: {m[0]} vs {m[1]} -> {winner_name}")
                    # Победитель идёт в полуфинал
                    # Определяем, в какой полуфинал (порядок)
                    if i == 0 or i == 1:
                        # идёт к top2[0]? Нужна логика
                        # Упростим: первый QF идёт к первому SF, второй QF ко второму SF, третий QF к первому SF
                        sf_idx = 0 if i < 2 else 0
                        if self.playoff_bracket["sf"][sf_idx][1] is None:
                            self.playoff_bracket["sf"][sf_idx][1] = winner_name
                        else:
                            self.playoff_bracket["sf"][sf_idx][0] = winner_name
                    updated = True
                    break
            if not updated:
                for i, m in enumerate(self.playoff_bracket["sf"]):
                    if m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                        m[2] = winner_name
                        self.matches.append(f"SF: {m[0]} vs {m[1]} -> {winner_name}")
                        # В финал
                        if self.playoff_bracket["final"][0] is None:
                            self.playoff_bracket["final"][0] = winner_name
                        else:
                            self.playoff_bracket["final"][1] = winner_name
                        updated = True
                        break
            if not updated:
                if self.playoff_bracket["final"][2] is None and ((self.playoff_bracket["final"][0] == t1 and self.playoff_bracket["final"][1] == t2) or (self.playoff_bracket["final"][0] == t2 and self.playoff_bracket["final"][1] == t1)):
                    self.playoff_bracket["final"][2] = winner_name
                    self.matches.append(f"FINAL: {t1} vs {t2} -> {winner_name}")
                    self.finished = True
                    self.winner = winner_name

    def is_finished(self):
        return self.finished

    def get_winner(self):
        return self.winner

    def get_matches_log(self):
        return self.matches

    def simulate_all_matches(self, ratings, ranks):
        # Симуляция всех матчей (автоматически)
        while not self.is_finished():
            # Находим любой несыгранный матч
            match_info = None
            if self.current_round < self.max_rounds:
                for m in self.round_matches:
                    if m[2] is False:
                        match_info = (m[0], m[1], True, False)
                        break
            else:
                # Проверить плей-офф
                for m in self.playoff_bracket["qf"]:
                    if m[2] is None:
                        match_info = (m[0], m[1], True, False)
                        break
                if not match_info:
                    for m in self.playoff_bracket["sf"]:
                        if m[2] is None:
                            match_info = (m[0], m[1], True, False)
                            break
                if not match_info and self.playoff_bracket["final"][2] is None:
                    match_info = (self.playoff_bracket["final"][0], self.playoff_bracket["final"][1], False, True)
            if match_info:
                t1_name, t2_name, bo3, bo5 = match_info
                # Найти объекты команд
                t1 = next(t for t in self.teams if t["name"] == t1_name)
                t2 = next(t for t in self.teams if t["name"] == t2_name) if t2_name else None
                if t2 is None:
                    # autowin
                    winner_name = t1_name
                else:
                    winner_name = play_match_and_update_rating(t1, t2, bo3, bo5, ratings, ranks)
                self.play_match(match_info, winner_name)
            else:
                break
        return self.winner

    def get_current_status(self):
        lines = [f"Турнир: {self.name} (Swiss System)"]
        if self.current_round < self.max_rounds:
            lines.append(f"Раунд {self.current_round+1}/{self.max_rounds}:")
            for m in self.round_matches:
                if m[2]:
                    lines.append(f"  {m[0]} vs {m[1]} -> {m[3]}")
                else:
                    lines.append(f"  {m[0]} vs {m[1]} - не сыгран")
            lines.append("Текущие победы:")
            for team in sorted(self.teams, key=lambda t: -self.records[t["name"]]):
                lines.append(f"  {team['name']}: {self.records[team['name']]} побед")
        else:
            lines.append("Плей-офф:")
            lines.append("  Четвертьфиналы:")
            for m in self.playoff_bracket["qf"]:
                if m[2]:
                    lines.append(f"    {m[0]} vs {m[1]} -> {m[2]}")
                else:
                    lines.append(f"    {m[0]} vs {m[1]} - ожидание")
            lines.append("  Полуфиналы:")
            for m in self.playoff_bracket["sf"]:
                if m[2]:
                    lines.append(f"    {m[0]} vs {m[1]} -> {m[2]}")
                else:
                    lines.append(f"    {m[0]} vs {m[1]} - ожидание")
            lines.append("  Финал:")
            f = self.playoff_bracket["final"]
            if f[2]:
                lines.append(f"    {f[0]} vs {f[1]} -> {f[2]}")
            else:
                lines.append(f"    {f[0]} vs {f[1]} - ожидание")
        return "\n".join(lines)