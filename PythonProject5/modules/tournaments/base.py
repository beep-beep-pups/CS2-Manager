from abc import ABC, abstractmethod

class Tournament(ABC):
    @abstractmethod
    def get_next_match_for_team(self, team_name):
        """Возвращает (team1, team2, is_bo3, is_bo5) или None, если нет матча"""
        pass

    @abstractmethod
    def play_match(self, match, winner_name):
        """Записывает победителя и продвигает по сетке"""
        pass

    @abstractmethod
    def is_finished(self):
        pass

    @abstractmethod
    def get_winner(self):
        pass

    @abstractmethod
    def get_matches_log(self):
        """Возвращает список строк с результатами сыгранных матчей"""
        pass

    @abstractmethod
    def simulate_all_matches(self, ratings, ranks):
        """Симулирует все матчи турнира без участия игрока"""
        pass

    @abstractmethod
    def get_current_status(self):
        """Возвращает текст для отображения в Tables"""
        pass