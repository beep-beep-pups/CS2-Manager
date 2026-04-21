import pygame
import sys
import random
import json
import os
from modules.tournament_gen import tournament_names
from modules.tournaments.one_elim import OneElimination
from modules.tournaments.swiss import SwissSystem
from modules.tournaments.double_elim_groups import DoubleEliminationGroups
from modules.rating import START_RATING
from modules.match_sim import play_match_and_update_rating
from modules.graphics_match import run_match_simulation
from modules.ui import Button, draw_text
from modules.ui_tables import show_tables_screen
from modules.save_load import save_game, load_game

pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 1400, 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("CS2 Manager")
clock = pygame.time.Clock()
FPS = 60

try:
    font_title = pygame.font.Font(None, 80)
    font_button = pygame.font.Font(None, 60)
    font_small = pygame.font.Font(None, 24)
    font_medium = pygame.font.Font(None, 32)
    font_large = pygame.font.Font(None, 48)
except:
    font_title = pygame.font.SysFont('Arial', 80)
    font_button = pygame.font.SysFont('Arial', 60)
    font_small = pygame.font.SysFont('Arial', 24)
    font_medium = pygame.font.SysFont('Arial', 32)
    font_large = pygame.font.SysFont('Arial', 48)

WHITE = (255,255,255); BLACK = (0,0,0); GRAY = (100,100,100); LIGHT_GRAY = (200,200,200)
DARK_GRAY = (50,50,50); BLUE = (50,100,200); RED = (200,50,50); GREEN = (50,200,50); YELLOW = (255,255,0)

with open("data/teams.json", "r", encoding="utf-8") as f:
    teams_data = json.load(f)

for team in teams_data:
    total_skill = sum(p["skill"] for p in team["players"])
    team["team_skill"] = total_skill // len(team["players"])

teams_by_name = {team["name"]: team for team in teams_data}

user_team = None
ratings = {team["name"]: START_RATING for team in teams_data}
season = 0
current_tournament_idx = 0
current_tournament = None
tournaments_results = []
career_active = False
season_active = False
waiting_for_next_tournament = False

def update_ranks():
    sorted_teams = sorted(ratings.items(), key=lambda x: -x[1])
    return {name: i+1 for i, (name, _) in enumerate(sorted_teams)}

def start_next_tournament():
    global current_tournament, current_tournament_idx, season_active, waiting_for_next_tournament
    if current_tournament_idx >= len(tournament_names):
        season_active = False
        waiting_for_next_tournament = False
        current_tournament = None
        save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)
        return
    name = tournament_names[current_tournament_idx]
    operator = name.split()[0]
    sorted_teams = sorted(teams_data, key=lambda t: -ratings[t["name"]])
    participating_teams = sorted_teams[:16]
    if operator == "EWC":
        current_tournament = OneElimination(name, participating_teams)
    elif operator in ("IEM", "ESL"):
        current_tournament = SwissSystem(name, participating_teams)
    else:
        current_tournament = DoubleEliminationGroups(name, participating_teams)
    waiting_for_next_tournament = False
    save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)

def select_team_screen():
    selected = None
    scroll_y = 0
    font_team = pygame.font.Font(None, 36)
    title_font = pygame.font.Font(None, 48)
    running = True
    while running:
        screen.fill(DARK_GRAY)
        draw_text(screen, "SELECT YOUR TEAM", SCREEN_WIDTH//2, 50, YELLOW, title_font, center=True)
        y = 100 + scroll_y
        for i, team in enumerate(teams_data):
            if 80 < y < SCREEN_HEIGHT - 50:
                color = WHITE
                mx, my = pygame.mouse.get_pos()
                if y <= my <= y+30 and SCREEN_WIDTH//2 - 150 <= mx <= SCREEN_WIDTH//2 + 150:
                    color = YELLOW
                draw_text(screen, f"{i+1}. {team['name']}", SCREEN_WIDTH//2, y, color, font_team, center=True)
            y += 35
        draw_text(screen, "Use mouse wheel to scroll | Click to select", SCREEN_WIDTH//2, SCREEN_HEIGHT-30, GRAY, font_small, center=True)
        pygame.display.flip()
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                y = 100 + scroll_y
                for team in teams_data:
                    if y <= my <= y+30 and SCREEN_WIDTH//2 - 150 <= mx <= SCREEN_WIDTH//2 + 150:
                        selected = team["name"]
                        running = False
                        break
                    y += 35
            if event.type == pygame.MOUSEWHEEL:
                scroll_y += event.y * 20
                scroll_y = min(scroll_y, 0)
                max_scroll = -(len(teams_data) * 35 - (SCREEN_HEIGHT - 150))
                scroll_y = max(scroll_y, max_scroll)
        if selected:
            return selected
    return None

def start_new_career():
    global user_team, ratings, season, current_tournament_idx, current_tournament, career_active, season_active, tournaments_results, waiting_for_next_tournament
    chosen = select_team_screen()
    if chosen is None:
        return
    user_team = chosen
    ratings = {team["name"]: START_RATING for team in teams_data}
    season = 0
    current_tournament_idx = 0
    tournaments_results = []
    career_active = True
    season_active = True
    waiting_for_next_tournament = False
    start_next_tournament()
    save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)

def start_new_season():
    global season, current_tournament_idx, current_tournament, season_active, waiting_for_next_tournament, tournaments_results
    if not career_active or season_active:
        return
    season += 1
    current_tournament_idx = 0
    tournaments_results = []
    season_active = True
    waiting_for_next_tournament = False
    start_next_tournament()
    save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)

def play_user_match():
    global waiting_for_next_tournament, current_tournament, current_tournament_idx, tournaments_results, ratings, season_active
    if not career_active or not season_active or current_tournament is None:
        return
    match = current_tournament.get_next_match_for_team(user_team)
    if match is None:
        if current_tournament.is_finished():
            winner = current_tournament.get_winner()
            tournaments_results.append(winner)
            current_tournament_idx += 1
            if current_tournament_idx < len(tournament_names):
                start_next_tournament()
            else:
                season_active = False
            save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)
        else:
            ranks = update_ranks()
            current_tournament.simulate_all_matches(ratings, ranks)
            if current_tournament.is_finished():
                winner = current_tournament.get_winner()
                tournaments_results.append(winner)
                current_tournament_idx += 1
                if current_tournament_idx < len(tournament_names):
                    start_next_tournament()
                else:
                    season_active = False
            save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)
        return
    t1_name, t2_name, bo3, bo5 = match[0], match[1], match[2], match[3]
    t1_obj = teams_by_name[t1_name]
    t2_obj = teams_by_name[t2_name] if t2_name else None
    players1 = [p["name"] for p in t1_obj["players"]]
    players2 = [p["name"] for p in t2_obj["players"]] if t2_obj else []
    if t2_obj is None:
        winner_name = t1_name
    else:
        winner_name = run_match_simulation(t1_name, t2_name, t1_obj["team_skill"], t2_obj["team_skill"], players1, players2, bo3, bo5)
    ranks = update_ranks()
    if t2_obj:
        play_match_and_update_rating(t1_obj, t2_obj, bo3, bo5, ratings, ranks)
    current_tournament.play_match(match, winner_name)
    save_game(season, current_tournament_idx, user_team, ratings, tournaments_results, None)

def show_tables():
    show_tables_screen(screen, font_small, current_tournament, ratings, teams_data, season, current_tournament_idx, tournament_names, SCREEN_WIDTH, SCREEN_HEIGHT)

button_width, button_height = 300, 60
start_x = (SCREEN_WIDTH - button_width) // 2
start_y = 200
spacing = 20
buttons = []
actions = {
    "New Career": start_new_career,
    "New Season": start_new_season,
    "Match": play_user_match,
    "Tables": show_tables,
    "Exit": lambda: sys.exit()
}
for i, text in enumerate(["New Career", "New Season", "Match", "Tables", "Exit"]):
    btn = Button(start_x, start_y + i*(button_height+spacing), button_width, button_height,
                 text, font_button, DARK_GRAY, GRAY, actions[text])
    buttons.append(btn)

# Загрузка сохранения при старте
saved = load_game()
if saved:
    career_active = True
    season = saved.get("season", 0)
    current_tournament_idx = saved.get("tournament_idx", 0)
    user_team = saved.get("user_team_name")
    ratings = saved.get("ratings", {team["name"]: START_RATING for team in teams_data})
    tournaments_results = saved.get("tournaments_results", [])
    if current_tournament_idx < len(tournament_names):
        name = tournament_names[current_tournament_idx]
        operator = name.split()[0]
        sorted_teams = sorted(teams_data, key=lambda t: -ratings[t["name"]])
        participating_teams = sorted_teams[:16]
        if operator == "EWC":
            current_tournament = OneElimination(name, participating_teams)
        elif operator in ("IEM", "ESL"):
            current_tournament = SwissSystem(name, participating_teams)
        else:
            current_tournament = DoubleEliminationGroups(name, participating_teams)
        season_active = True
    else:
        season_active = False
    print("Загружено сохранение карьеры")

running = True
while running:
    screen.fill(WHITE)
    draw_text(screen, "CS2 MANAGER", SCREEN_WIDTH//2, 80, BLACK, font_title, center=True)
    if career_active:
        status_text = f"Career active | Team: {user_team} | Season: {season} | Tournament: {current_tournament_idx+1}/{len(tournament_names)}"
        if current_tournament and not current_tournament.is_finished():
            status_text += " (in progress)"
        elif season_active and current_tournament and current_tournament.is_finished():
            status_text += " (tournament finished, press New Season?)"
        elif not season_active:
            status_text += " (Season finished! Press New Season)"
        draw_text(screen, status_text, SCREEN_WIDTH//2, 150, BLACK, font_medium, center=True)
    else:
        draw_text(screen, "No active career. Press New Career", SCREEN_WIDTH//2, 150, BLACK, font_medium, center=True)
    for btn in buttons:
        btn.draw(screen)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        for btn in buttons:
            btn.handle_event(event)
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()