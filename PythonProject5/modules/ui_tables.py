import pygame
import sys
from modules.ui import draw_text

def show_tables_screen(screen, font_small, current_tournament, ratings, teams_data, season, current_tournament_idx, tournament_names, screen_width, screen_height):
    clock = pygame.time.Clock()
    scroll_y = 0
    running = True
    font_medium = pygame.font.Font(None, 28)
    font_title = pygame.font.Font(None, 36)

    WHITE = (255,255,255)
    BLACK = (0,0,0)
    GRAY = (100,100,100)
    LIGHT_GRAY = (200,200,200)
    DARK_GRAY = (50,50,50)

    while running:
        screen.fill(DARK_GRAY)
        draw_text(screen, "TOURNAMENT STATUS", screen_width//4, 30, WHITE, font_title, center=True)
        draw_text(screen, "TEAM RATINGS", screen_width*3//4, 30, WHITE, font_title, center=True)

        # Левая колонка: состояние текущего турнира (с проверкой на None)
        if current_tournament is not None:
            try:
                status_text = current_tournament.get_current_status()
                lines = status_text.split('\n')
                y = 70 + scroll_y
                for line in lines:
                    if 70 <= y < screen_height - 50:
                        draw_text(screen, line, 20, y, WHITE, font_small)
                    y += 25
            except Exception as e:
                draw_text(screen, f"Error: {e}", screen_width//4, screen_height//2, WHITE, font_small, center=True)
        else:
            draw_text(screen, "No active tournament", screen_width//4, screen_height//2, WHITE, font_small, center=True)

        # Правая колонка: рейтинг команд
        sorted_ratings = sorted(ratings.items(), key=lambda x: -x[1])
        y = 70 + scroll_y
        for i, (name, rating) in enumerate(sorted_ratings):
            if 70 <= y < screen_height - 50:
                team = next((t for t in teams_data if t["name"] == name), None)
                skill = team["team_skill"] if team else 0
                draw_text(screen, f"{i+1}. {name}  Rating: {rating}  Skill: {skill}", screen_width//2 + 20, y, WHITE, font_small)
            y += 25

        draw_text(screen, "Scroll wheel or Up/Down to scroll | ESC to return", screen_width//2, screen_height - 20, LIGHT_GRAY, font_small, center=True)

        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_UP:
                    scroll_y += 25
                elif event.key == pygame.K_DOWN:
                    scroll_y -= 25
            if event.type == pygame.MOUSEWHEEL:
                scroll_y += event.y * 25