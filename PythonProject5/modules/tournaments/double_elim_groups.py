import random
from modules.match_sim import play_match_and_update_rating
from .base import Tournament

class DoubleEliminationGroups(Tournament):
    def __init__(self, name, teams_list):
        self.name = name
        self.teams = teams_list[:16]
        sorted_teams = sorted(self.teams, key=lambda t: -t["team_skill"])
        group_a = []
        group_b = []
        for i, team in enumerate(sorted_teams):
            if i % 2 == 0:
                group_a.append(team)
            else:
                group_b.append(team)
        self.groups = {
            'A': GroupDoubleElimination('A', group_a),
            'B': GroupDoubleElimination('B', group_b)
        }
        self.playoff = PlayoffStage()
        self.finished = False
        self.winner = None
        self.matches_log = []

    def get_next_match_for_team(self, team_name):
        for group in self.groups.values():
            match = group.get_next_match_for_team(team_name)
            if match:
                return match
        return self.playoff.get_next_match_for_team(team_name)

    def play_match(self, match, winner_name):
        for group in self.groups.values():
            if group.has_match(match):
                group.play_match(match, winner_name)
                self.matches_log.append(group.matches_log[-1])
                if group.is_finished():
                    self._update_playoff_from_group(group)
                return
        self.playoff.play_match(match, winner_name)
        self.matches_log.append(f"{match[0]} vs {match[1]} -> {winner_name}")
        if self.playoff.is_finished():
            self.finished = True
            self.winner = self.playoff.get_winner()

    def _update_playoff_from_group(self, group):
        results = group.get_playoff_qualifiers()
        self.playoff.add_group_results(group.name, results)

    def is_finished(self):
        return self.finished

    def get_winner(self):
        return self.winner

    def get_matches_log(self):
        return self.matches_log

    def simulate_all_matches(self, ratings, ranks):
        for group in self.groups.values():
            group.simulate_all_matches(ratings, ranks)
            self._update_playoff_from_group(group)
        self.playoff.simulate_all_matches(ratings, ranks)
        self.finished = True
        self.winner = self.playoff.get_winner()
        return self.winner

    def get_current_status(self):
        lines = [f"Турнир: {self.name} (Double Elimination Groups + Playoffs)"]
        for group in self.groups.values():
            lines.append(group.get_current_status())
        lines.append(self.playoff.get_current_status())
        return "\n".join(lines)


class GroupDoubleElimination:
    def __init__(self, name, teams):
        self.name = name
        self.teams = teams
        self.matches_log = []
        self.upper = self._create_upper()
        self.lower = self._create_lower()
        self.results = None
        self.finished = False

    def _create_upper(self):
        qf = []
        for i in range(0, 8, 2):
            qf.append([self.teams[i]["name"], self.teams[i+1]["name"], None])
        sf = [[None, None, None], [None, None, None]]
        final = [None, None, None]
        return [qf, sf, final]

    def _create_lower(self):
        round1 = [[None, None, None] for _ in range(4)]
        round2 = [[None, None, None] for _ in range(2)]
        final = [None, None, None]
        return [round1, round2, final]

    def get_next_match_for_team(self, team_name):
        for r, round_matches in enumerate(self.upper):
            for idx, m in enumerate(round_matches):
                if m is not None and m[2] is None and (m[0] == team_name or m[1] == team_name):
                    return (m[0], m[1], True, False, 'group', self.name, (r, idx))
        for r, round_matches in enumerate(self.lower):
            for idx, m in enumerate(round_matches):
                if m is not None and m[2] is None and (m[0] == team_name or m[1] == team_name):
                    return (m[0], m[1], True, False, 'group', self.name, (r, idx))
        return None

    def has_match(self, match):
        t1, t2 = match[0], match[1]
        team_names = [t["name"] for t in self.teams]
        return t1 in team_names or t2 in team_names

    def play_match(self, match, winner_name):
        t1, t2 = match[0], match[1]
        for r, round_matches in enumerate(self.upper):
            for idx, m in enumerate(round_matches):
                if m is not None and m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                    m[2] = winner_name
                    self.matches_log.append(f"Group {self.name} Upper R{r}: {t1} vs {t2} -> {winner_name}")
                    if r == 0:
                        next_r = 1
                        next_idx = idx // 2
                        if self.upper[next_r][next_idx][0] is None:
                            self.upper[next_r][next_idx][0] = winner_name
                        else:
                            self.upper[next_r][next_idx][1] = winner_name
                    elif r == 1:
                        next_r = 2
                        if self.upper[next_r][0] is None:
                            self.upper[next_r][0] = winner_name
                        else:
                            self.upper[next_r][1] = winner_name
                    elif r == 2:
                        self.results = {'upper_winner': winner_name}
                        loser = t2 if winner_name == t1 else t1
                        self.lower[2][0] = loser
                        if 'lower_winner' in self.results:
                            self.finished = True
                    return
        for r, round_matches in enumerate(self.lower):
            for idx, m in enumerate(round_matches):
                if m is not None and m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                    m[2] = winner_name
                    self.matches_log.append(f"Group {self.name} Lower R{r}: {t1} vs {t2} -> {winner_name}")
                    if r == 0:
                        next_idx = idx // 2
                        if self.lower[1][next_idx][0] is None:
                            self.lower[1][next_idx][0] = winner_name
                        else:
                            self.lower[1][next_idx][1] = winner_name
                    elif r == 1:
                        if self.lower[2][0] is None:
                            self.lower[2][0] = winner_name
                        else:
                            self.lower[2][1] = winner_name
                    elif r == 2:
                        self.results['lower_winner'] = winner_name
                        if 'upper_winner' in self.results:
                            self.finished = True
                    return

    def is_finished(self):
        return self.finished

    def get_playoff_qualifiers(self):
        return {
            'upper_winner': self.results['upper_winner'],
            'upper_final_loser': self.lower[2][0],
            'lower_winner': self.results['lower_winner']
        }

    def simulate_all_matches(self, ratings, ranks):
        while not self.is_finished():
            match_info = self._get_any_match()
            if match_info:
                t1_name, t2_name, bo3, bo5, *_ = match_info
                t1 = next(t for t in self.teams if t["name"] == t1_name)
                t2 = next(t for t in self.teams if t["name"] == t2_name)
                winner = play_match_and_update_rating(t1, t2, bo3, bo5, ratings, ranks)
                self.play_match(match_info, winner)
            else:
                break
        return self.results

    def _get_any_match(self):
        for round_matches in self.upper:
            for m in round_matches:
                if m is not None and m[2] is None and m[0] and m[1]:
                    return (m[0], m[1], True, False, 'group', self.name, (0, 0))
        for round_matches in self.lower:
            for m in round_matches:
                if m is not None and m[2] is None and m[0] and m[1]:
                    return (m[0], m[1], True, False, 'group', self.name, (0, 0))
        return None

    def get_current_status(self):
        lines = [f"  Группа {self.name}:"]
        lines.append("    Верхняя сетка:")
        round_names = ["Четвертьфиналы", "Полуфиналы", "Финал"]
        for r, name in enumerate(round_names):
            lines.append(f"      {name}:")
            for m in self.upper[r]:
                if m is not None:
                    if m[2]:
                        lines.append(f"        {m[0]} vs {m[1]} -> {m[2]}")
                    elif m[0] and m[1]:
                        lines.append(f"        {m[0]} vs {m[1]} - ожидание")
        lines.append("    Нижняя сетка:")
        round_names = ["1-й раунд", "2-й раунд", "Финал"]
        for r, name in enumerate(round_names):
            lines.append(f"      {name}:")
            for m in self.lower[r]:
                if m is not None:
                    if m[2]:
                        lines.append(f"        {m[0]} vs {m[1]} -> {m[2]}")
                    elif m[0] and m[1]:
                        lines.append(f"        {m[0]} vs {m[1]} - ожидание")
        return "\n".join(lines)


class PlayoffStage:
    def __init__(self):
        self.quarterfinals = []
        self.semifinals = []
        self.final = [None, None, None]
        self.qualified = {'A': None, 'B': None}
        self.finished = False
        self.winner = None
        self.matches_log = []

    def add_group_results(self, group_name, results):
        self.qualified[group_name] = results
        if self.qualified['A'] and self.qualified['B']:
            self._create_bracket()

    def _create_bracket(self):
        qf1 = [self.qualified['A']['upper_final_loser'], self.qualified['B']['lower_winner'], None]
        qf2 = [self.qualified['B']['upper_final_loser'], self.qualified['A']['lower_winner'], None]
        self.quarterfinals = [qf1, qf2]
        self.semifinals = [
            [self.qualified['A']['upper_winner'], None, None],
            [self.qualified['B']['upper_winner'], None, None]
        ]

    def get_next_match_for_team(self, team_name):
        for m in self.quarterfinals:
            if m is not None and m[2] is None and (m[0] == team_name or m[1] == team_name):
                return (m[0], m[1], True, False, 'playoff', None, None)
        for m in self.semifinals:
            if m is not None and m[2] is None and (m[0] == team_name or m[1] == team_name):
                return (m[0], m[1], True, False, 'playoff', None, None)
        if self.final[2] is None and (self.final[0] == team_name or self.final[1] == team_name):
            return (self.final[0], self.final[1], False, True, 'playoff', None, None)
        return None

    def play_match(self, match, winner_name):
        t1, t2 = match[0], match[1]
        for m in self.quarterfinals:
            if m is not None and m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                m[2] = winner_name
                self.matches_log.append(f"QF: {t1} vs {t2} -> {winner_name}")
                if m is self.quarterfinals[0]:
                    self.semifinals[0][1] = winner_name
                else:
                    self.semifinals[1][1] = winner_name
                return
        for m in self.semifinals:
            if m is not None and m[2] is None and ((m[0] == t1 and m[1] == t2) or (m[0] == t2 and m[1] == t1)):
                m[2] = winner_name
                self.matches_log.append(f"SF: {t1} vs {t2} -> {winner_name}")
                if self.final[0] is None:
                    self.final[0] = winner_name
                else:
                    self.final[1] = winner_name
                return
        if self.final[2] is None and ((self.final[0] == t1 and self.final[1] == t2) or (self.final[0] == t2 and self.final[1] == t1)):
            self.final[2] = winner_name
            self.matches_log.append(f"FINAL: {t1} vs {t2} -> {winner_name}")
            self.finished = True
            self.winner = winner_name

    def is_finished(self):
        return self.finished

    def get_winner(self):
        return self.winner

    def simulate_all_matches(self, ratings, ranks):
        while not self.is_finished():
            match_info = self._get_any_match()
            if match_info:
                t1_name, t2_name, bo3, bo5, *_ = match_info
                winner = random.choice([t1_name, t2_name])
                self.play_match(match_info, winner)
            else:
                break

    def _get_any_match(self):
        for m in self.quarterfinals:
            if m is not None and m[2] is None and m[0] and m[1]:
                return (m[0], m[1], True, False, 'playoff', None, None)
        for m in self.semifinals:
            if m is not None and m[2] is None and m[0] and m[1]:
                return (m[0], m[1], True, False, 'playoff', None, None)
        if self.final[2] is None and self.final[0] and self.final[1]:
            return (self.final[0], self.final[1], False, True, 'playoff', None, None)
        return None

    def get_current_status(self):
        lines = ["  Плей-офф:"]
        lines.append("    Четвертьфиналы:")
        for m in self.quarterfinals:
            if m is not None:
                if m[2]:
                    lines.append(f"      {m[0]} vs {m[1]} -> {m[2]}")
                elif m[0] and m[1]:
                    lines.append(f"      {m[0]} vs {m[1]} - ожидание")
        lines.append("    Полуфиналы:")
        for m in self.semifinals:
            if m is not None:
                if m[2]:
                    lines.append(f"      {m[0]} vs {m[1]} -> {m[2]}")
                elif m[0] and m[1]:
                    lines.append(f"      {m[0]} vs {m[1]} - ожидание")
        lines.append("    Финал (BO5):")
        if self.final[2]:
            lines.append(f"      {self.final[0]} vs {self.final[1]} -> {self.final[2]}")
        elif self.final[0] and self.final[1]:
            lines.append(f"      {self.final[0]} vs {self.final[1]} - ожидание")
        return "\n".join(lines)