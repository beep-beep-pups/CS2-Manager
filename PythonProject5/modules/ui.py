import pygame

def draw_text(surface, text, x, y, color, font, center=False):
    text_surf = font.render(text, True, color)
    if center:
        rect = text_surf.get_rect(center=(x, y))
        surface.blit(text_surf, rect)
    else:
        surface.blit(text_surf, (x, y))

class Button:
    def __init__(self, x, y, w, h, text, font, color, hover_color, action=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.hovered = False

    def draw(self, surface):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (255,255,255), self.rect, 2)
        draw_text(surface, self.text, self.rect.centerx, self.rect.centery, (255,255,255), self.font, center=True)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered and self.action:
                self.action()