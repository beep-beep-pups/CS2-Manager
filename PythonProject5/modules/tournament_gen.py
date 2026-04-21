import random
from collections import Counter

def build_constrained_schedule(operators, fixed_positions, forbidden_at_positions):
    n = len(operators)
    freq_needed = Counter(operators)
    schedule = [None] * n
    for idx, op in fixed_positions.items():
        if freq_needed[op] == 0:
            raise ValueError(f"Оператор {op} не имеет свободных копий для позиции {idx+1}")
        if op in forbidden_at_positions.get(idx, set()):
            raise ValueError(f"Оператор {op} запрещён на позиции {idx+1}")
    def backtrack(pos, last_op, freq_left):
        if pos == n:
            return True
        if pos in fixed_positions:
            op = fixed_positions[pos]
            if freq_left[op] == 0 or op == last_op:
                return False
            candidates = [op]
        else:
            candidates = [op for op, cnt in freq_left.items() if cnt > 0 and op != last_op]
            if pos in forbidden_at_positions:
                candidates = [op for op in candidates if op not in forbidden_at_positions[pos]]
        random.shuffle(candidates)
        for op in candidates:
            schedule[pos] = op
            freq_left[op] -= 1
            if backtrack(pos+1, op, freq_left):
                return True
            freq_left[op] += 1
            schedule[pos] = None
        return False
    if not backtrack(0, None, freq_needed.copy()):
        raise RuntimeError("Не удалось составить расписание")
    return schedule

def create_tournament_name(cities, operators, unique_cities=True, fixed_positions=None, forbidden_at_positions=None):
    if fixed_positions is None: fixed_positions = {}
    if forbidden_at_positions is None: forbidden_at_positions = {}
    shuffled_operators = build_constrained_schedule(operators, fixed_positions, forbidden_at_positions)
    if unique_cities:
        if len(cities) < len(operators):
            raise ValueError("Недостаточно городов")
        chosen_cities = random.sample(cities, len(operators))
    else:
        chosen_cities = [random.choice(cities) for _ in operators]
    return [f"{op} {city}" for op, city in zip(shuffled_operators, chosen_cities)]

# Данные
cities = ["Berlin","Abu Dhabi","Astana","Austin","Belgrade","Bucharest","Budapest","Chennai","Chengdu","Chorzow","Cluj-Napoca","Cologne","Copenhagen","Coventry","Dallas","Doha","Fort Worth","Katowice","Krakow","Lisbon","Melbourne","Ottawa","Riga","Rotterdam","Shangai","Shenzhen","Singapore","Stockholm","Sydney","Ulaanbatar","Malta"]
operators = ["IEM","IEM","IEM","IEM","IEM","Blast","Blast","Blast","Blast","ESL","ESL","ESL","ESL","ESL","PGL","PGL","PGL","Starllader","Fissure","EWC"]
fixed = {13: "EWC", 16: "Fissure"}
forbidden = {9: {"EWC", "Fissure"}, 19: {"EWC", "Fissure"}}
tournament_names = create_tournament_name(cities, operators, unique_cities=False, fixed_positions=fixed, forbidden_at_positions=forbidden)