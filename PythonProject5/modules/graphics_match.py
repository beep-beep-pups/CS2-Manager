import pygame
import random
import time
import sys

def run_match_simulation(team1_name, team2_name, team1_skill, team2_skill, players1, players2, bo3=True, bo5=False):
    if not pygame.get_init():
        pygame.init()
    try:
        screen = pygame.display.set_mode((1024, 768))
        pygame.display.set_caption("CS2 Match Simulator")
    except pygame.error:
        pygame.display.init()
        screen = pygame.display.set_mode((1024, 768))
        pygame.display.set_caption("CS2 Match Simulator")

    WIDTH, HEIGHT = 1024, 768
    clock = pygame.time.Clock()
    FPS = 60

    font = pygame.font.Font(None, 32)
    big_font = pygame.font.Font(None, 48)
    medium_font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)

    BLACK = (0,0,0); WHITE = (255,255,255); RED = (200,50,50); BLUE = (50,100,200)
    GREEN = (50,200,50); GRAY = (100,100,100); DARK_GRAY = (50,50,50); YELLOW = (255,255,0); ORANGE = (255,165,0)

    matches_to_win = 3 if bo5 else 2
    team1_wins_maps = 0
    team2_wins_maps = 0
    current_map_num = 1
    all_maps = ["Mirage", "Inferno", "Dust II", "Nuke", "Overpass", "Ancient", "Vertigo"]

    abort_graphics = False

    # ---------- Пик и бан (интерактивный) ----------
    def interactive_pick_ban(available_maps):
        nonlocal screen
        temp_ban_message = None
        temp_message_end = 0

        def draw_pick_ban_screen_with_message(cards, prompt):
            nonlocal temp_ban_message, temp_message_end
            screen.fill(DARK_GRAY)
            title = big_font.render(prompt, True, YELLOW)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 30))
            if cards:
                card_width = 180
                card_height = 80
                margin = 20
                start_x = (WIDTH - (card_width * 3 + margin * 2)) // 2
                start_y = 150
                for i, card in enumerate(cards):
                    x = start_x + (card_width + margin) * (i % 3)
                    y = start_y + (card_height + margin) * (i // 3)
                    pygame.draw.rect(screen, ORANGE, (x, y, card_width, card_height), border_radius=10)
                    pygame.draw.rect(screen, BLACK, (x, y, card_width, card_height), 3, border_radius=10)
                    text = font.render(card, True, BLACK)
                    screen.blit(text, (x + card_width//2 - text.get_width()//2, y + card_height//2 - text.get_height()//2))
                remaining_text = small_font.render(f"Осталось карт: {len(cards)}", True, WHITE)
                screen.blit(remaining_text, (WIDTH - 150, HEIGHT - 50))
            if temp_ban_message and time.time() < temp_message_end:
                msg_surf = big_font.render(temp_ban_message, True, WHITE)
                bg_rect = msg_surf.get_rect(center=(WIDTH//2, HEIGHT - 120))
                pygame.draw.rect(screen, BLACK, bg_rect.inflate(20, 10))
                pygame.draw.rect(screen, GRAY, bg_rect.inflate(20, 10), 2)
                screen.blit(msg_surf, bg_rect)
            elif temp_ban_message:
                temp_ban_message = None
            if cards:
                help_text = small_font.render("Нажмите на карту мышкой, чтобы забанить", True, WHITE)
                screen.blit(help_text, (WIDTH//2 - help_text.get_width()//2, HEIGHT - 40))
            pygame.display.flip()

        def get_card_index_from_pos(x, y, cards):
            if not cards:
                return None
            card_width = 180
            card_height = 80
            margin = 20
            start_x = (WIDTH - (card_width * 3 + margin * 2)) // 2
            start_y = 150
            for i in range(len(cards)):
                row = i // 3
                col = i % 3
                rect_x = start_x + (card_width + margin) * col
                rect_y = start_y + (card_height + margin) * row
                if rect_x <= x <= rect_x + card_width and rect_y <= y <= rect_y + card_height:
                    return i
            return None

        available = available_maps.copy()
        BAN_DISPLAY_TIME = 1.5

        for step in range(3):
            waiting = True
            while waiting:
                draw_pick_ban_screen_with_message(available, f"Ваш бан #{step+1}. Нажмите на карту")
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                        return None
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        x, y = pygame.mouse.get_pos()
                        card_index = get_card_index_from_pos(x, y, available)
                        if card_index is not None:
                            banned = available.pop(card_index)
                            temp_ban_message = f"{team1_name} забанила {banned}"
                            temp_message_end = time.time() + BAN_DISPLAY_TIME
                            waiting = False
                            start_wait = time.time()
                            while time.time() - start_wait < BAN_DISPLAY_TIME:
                                draw_pick_ban_screen_with_message(available, f"Бан #{step+1} выполнен")
                                clock.tick(FPS)
                                for e in pygame.event.get():
                                    if e.type == pygame.QUIT:
                                        pygame.quit()
                                        sys.exit()
                                    if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                                        return None
                            temp_ban_message = None
            if available:
                banned = random.choice(available)
                available.remove(banned)
                temp_ban_message = f"{team2_name} забанила {banned}"
                temp_message_end = time.time() + BAN_DISPLAY_TIME
                start_wait = time.time()
                while time.time() - start_wait < BAN_DISPLAY_TIME:
                    draw_pick_ban_screen_with_message(available, f"Бот банит #{step+1}")
                    clock.tick(FPS)
                    for e in pygame.event.get():
                        if e.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                            return None
                temp_ban_message = None

        if len(available) == 1:
            chosen_map = available[0]
            for msg in [f"Осталась карта: {chosen_map}!", f"Играем на {chosen_map}"]:
                temp_ban_message = msg
                temp_message_end = time.time() + 1.2
                start_wait = time.time()
                while time.time() - start_wait < 1.2:
                    draw_pick_ban_screen_with_message(None, "Карта выбрана")
                    clock.tick(FPS)
                    for e in pygame.event.get():
                        if e.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                            return None
                temp_ban_message = None
        else:
            chosen_map = random.choice(available)
            temp_ban_message = f"Выбрана карта: {chosen_map}"
            temp_message_end = time.time() + 1.5
            start_wait = time.time()
            while time.time() - start_wait < 1.5:
                draw_pick_ban_screen_with_message(None, "Карта выбрана")
                clock.tick(FPS)
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                        return None
            temp_ban_message = None
        return chosen_map

    def simulate_map(map_name):
        nonlocal abort_graphics
        rounds1 = 0
        rounds2 = 0
        current_round = 1
        sides_switched = False
        map_winner = None
        kill_messages = []
        pending_kills = []
        next_kill_time = 0
        KILL_DELAY_RANGE = (0.5, 1.2)
        round_result_message = None
        round_end_time = 0
        ROUND_END_DELAY = 2.0
        RESULT_DELAY = 0.67
        pending_round_winner = None
        pending_round_number = None
        last_kill_time = 0
        waiting_for_result = False
        round_in_progress = False
        round_ended = False
        paused = False
        map_finished = False

        def add_kill_to_queue(text):
            pending_kills.append(text)

        def add_round_result(text):
            nonlocal round_result_message
            round_result_message = text

        def update_kill_feed():
            nonlocal next_kill_time, kill_messages, pending_kills
            if pending_kills and time.time() >= next_kill_time:
                kill_messages.append(pending_kills.pop(0))
                if len(kill_messages) > 12:
                    kill_messages.pop(0)
                next_kill_time = time.time() + random.uniform(*KILL_DELAY_RANGE)

        def clear_round_messages():
            nonlocal kill_messages, round_result_message, pending_kills, next_kill_time
            kill_messages.clear()
            round_result_message = None
            pending_kills.clear()
            next_kill_time = 0

        def draw_background():
            screen.fill(DARK_GRAY)
            pygame.draw.rect(screen, (30,30,40), (0,0,WIDTH,100))
            pygame.draw.line(screen, GRAY, (0,100), (WIDTH,100),2)

        def draw_scoreboard():
            match_score = big_font.render(f"{team1_wins_maps} : {team2_wins_maps}", True, YELLOW)
            screen.blit(match_score, (WIDTH//2 - match_score.get_width()//2, 10))
            score_text = font.render(f"Map {current_map_num}: {rounds1} : {rounds2}", True, WHITE)
            screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 60))
            name1 = font.render(team1_name, True, BLUE)
            name2 = font.render(team2_name, True, RED)
            screen.blit(name1, (WIDTH//2 - 180, 90))
            screen.blit(name2, (WIDTH//2 + 80, 90))
            round_text = font.render(f"Раунд {current_round} / MR12", True, WHITE)
            screen.blit(round_text, (20,20))
            map_text = font.render(f"Карта: {map_name}", True, YELLOW)
            screen.blit(map_text, (WIDTH-200,20))
            if sides_switched:
                switch_text = small_font.render("Стороны поменяны", True, YELLOW)
                screen.blit(switch_text, (WIDTH//2-70,125))
            if paused:
                pause_surf = big_font.render("PAUSED", True, YELLOW)
                screen.blit(pause_surf, (WIDTH//2 - pause_surf.get_width()//2, HEIGHT//2))

        def draw_center_kill_feed():
            if not kill_messages: return
            start_y = HEIGHT//2 - (len(kill_messages)*30)//2
            for i, msg in enumerate(kill_messages):
                text_surf = medium_font.render(msg, True, WHITE)
                x = WIDTH//2 - text_surf.get_width()//2
                y = start_y + i*35
                bg_rect = pygame.Rect(x-10, y-5, text_surf.get_width()+20, text_surf.get_height()+10)
                pygame.draw.rect(screen, BLACK, bg_rect)
                pygame.draw.rect(screen, GRAY, bg_rect,1)
                screen.blit(text_surf, (x,y))

        def draw_round_result():
            if round_result_message and not map_finished:
                text_surf = big_font.render(round_result_message, True, YELLOW)
                bg_rect = text_surf.get_rect(center=(WIDTH//2, HEIGHT//2+150))
                pygame.draw.rect(screen, BLACK, bg_rect.inflate(20,10))
                pygame.draw.rect(screen, GRAY, bg_rect.inflate(20,10),2)
                screen.blit(text_surf, bg_rect)

        def draw_round_indicator():
            x1, y = WIDTH//2-200, 140
            w1 = int((rounds1/13)*200) if rounds1<13 else 200
            w2 = int((rounds2/13)*200) if rounds2<13 else 200
            pygame.draw.rect(screen, BLUE, (x1, y, w1,20))
            pygame.draw.rect(screen, RED, (x1+400-w2, y, w2,20))
            pygame.draw.rect(screen, WHITE, (x1, y, 400,20),2)

        def draw_map_result():
            if map_finished:
                s = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
                s.fill((0,0,0,180))
                screen.blit(s, (0,0))
                text = big_font.render(f"ПОБЕДА НА КАРТЕ: {map_winner}!", True, GREEN)
                screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2-50))
                restart = small_font.render("Нажмите любую клавишу для продолжения...", True, WHITE)
                screen.blit(restart, (WIDTH//2 - restart.get_width()//2, HEIGHT//2+50))

        def draw_all():
            draw_background()
            draw_scoreboard()
            draw_round_indicator()
            draw_center_kill_feed()
            draw_round_result()
            draw_map_result()

        def simulate_round():
            nonlocal sides_switched, rounds1, rounds2, current_round, map_finished, map_winner, pending_round_winner, pending_round_number
            if current_round == 13 and not sides_switched:
                sides_switched = True
                add_kill_to_queue("🔁 КОМАНДЫ МЕНЯЮТСЯ СТОРОНАМИ!")
            if sides_switched:
                skill1 = team2_skill
                skill2 = team1_skill
            else:
                skill1 = team1_skill
                skill2 = team2_skill

            prob = max(0.05, min(0.95, 0.5 + (skill1 - skill2) / 200.0 + random.uniform(-0.08, 0.08)))
            kills1 = 0
            kills2 = 0
            available1 = players1.copy()
            available2 = players2.copy()
            weapons = ['AK-47', 'M4A4', 'AWP', 'Deagle', 'M4A1-S', 'SSG 08']

            while kills1 < 5 and kills2 < 5:
                if random.random() < prob:
                    if available2:
                        killer = random.choice(available1) if available1 else random.choice(players1)
                        victim = random.choice(available2)
                        weapon = random.choice(weapons)
                        add_kill_to_queue(f"{killer} ({team1_name}) {weapon} {victim} ({team2_name})")
                        available2.remove(victim)
                        kills1 += 1
                else:
                    if available1:
                        killer = random.choice(available2) if available2 else random.choice(players2)
                        victim = random.choice(available1)
                        weapon = random.choice(weapons)
                        add_kill_to_queue(f"{killer} ({team2_name}) {weapon} {victim} ({team1_name})")
                        available1.remove(victim)
                        kills2 += 1

            winner_name = team1_name if kills1 >= 5 else team2_name
            pending_round_winner = winner_name
            pending_round_number = current_round

        while not map_finished and not abort_graphics:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        paused = not paused
                    if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        abort_graphics = True
                        return None

            if not paused and not map_finished:
                now = time.time()
                if not round_in_progress and not round_ended:
                    simulate_round()
                    round_in_progress = True

                if round_in_progress:
                    update_kill_feed()
                    if not pending_kills and pending_round_winner is not None and not waiting_for_result:
                        waiting_for_result = True
                        last_kill_time = now
                    if waiting_for_result and (now - last_kill_time >= RESULT_DELAY):
                        add_round_result(f"🏆 {pending_round_winner} выиграли раунд {pending_round_number}!")
                        round_ended = True
                        round_end_time = now + ROUND_END_DELAY
                        round_in_progress = False
                        waiting_for_result = False

                if round_ended and now >= round_end_time:
                    if pending_round_winner == team1_name:
                        rounds1 += 1
                    else:
                        rounds2 += 1
                    if rounds1 >= 13:
                        map_finished = True
                        map_winner = team1_name
                        round_result_message = f"КАРТУ ВЫИГРАЛА {team1_name} ({rounds1}:{rounds2})"
                        round_ended = False
                    elif rounds2 >= 13:
                        map_finished = True
                        map_winner = team2_name
                        round_result_message = f"КАРТУ ВЫИГРАЛА {team2_name} ({rounds1}:{rounds2})"
                        round_ended = False
                    else:
                        current_round += 1
                        clear_round_messages()
                        round_ended = False
                        pending_round_winner = None
                        pending_round_number = None

            draw_all()
            pygame.display.flip()

            if map_finished:
                wait = True
                while wait:
                    for e in pygame.event.get():
                        if e.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        if e.type == pygame.KEYDOWN:
                            wait = False
                    clock.tick(FPS)
                return map_winner
        return None

    # Основной цикл матча (по картам)
    map_idx = 0
    while team1_wins_maps < matches_to_win and team2_wins_maps < matches_to_win and not abort_graphics:
        # Пик/бан для каждой карты
        chosen_map = interactive_pick_ban(all_maps)
        if chosen_map is None or abort_graphics:
            abort_graphics = True
            break
        map_result = simulate_map(chosen_map)
        if abort_graphics:
            break
        if map_result == team1_name:
            team1_wins_maps += 1
        elif map_result == team2_name:
            team2_wins_maps += 1
        map_idx += 1
        current_map_num += 1

    if abort_graphics:
        while team1_wins_maps < matches_to_win and team2_wins_maps < matches_to_win:
            prob = 0.5 + (team1_skill - team2_skill) / 200.0
            prob = max(0.05, min(0.95, prob))
            wins1, wins2 = 0, 0
            while wins1 < 13 and wins2 < 13:
                if random.random() < prob:
                    wins1 += 1
                else:
                    wins2 += 1
            if wins1 > wins2:
                team1_wins_maps += 1
            else:
                team2_wins_maps += 1
        match_winner = team1_name if team1_wins_maps > team2_wins_maps else team2_name
    else:
        match_winner = team1_name if team1_wins_maps > team2_wins_maps else team2_name

    pygame.display.quit()
    return match_winner