import pygame
from constants import FONT_PAUSED_OPTIONS_SIZE, FONT_PAUSED_SIZE


class UI():
    def __init__(self):
        pass

    def click(self, pos):
        pass


class HUD(UI):
    def __init__(self):
        super().__init__()


class PauseMenu(UI):
    def __init__(self):
        self.font_pause_title = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_SIZE)
        self.font_pause_button = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_OPTIONS_SIZE)
        
        self.pause_buttons: dict[str, pygame.Rect] = {}
        
        self.width, self.height = pygame.display.get_surface().get_size()
        self.overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
    
    def draw(self, surface: pygame.Surface):
        #escurecer o jogo
        self.overlay.fill((0, 0, 0, 160))
        surface.blit(self.overlay, (0, 0))

        title = self.font_pause_title.render('PAUSED', True, 'orange')
        surface.blit(title, title.get_rect(center=(self.width // 2, self.height // 3)))

        mouse_pos = pygame.mouse.get_pos()

        btnW, btnH, gap = 160, 70, 20
        for i, (key, label) in enumerate([
            ('resume', 'Resume'), 
            ('settings', 'Settings'),
            ('quit', 'Exit')]):
            rect = pygame.Rect(0, 0, btnW, btnH)
            rect.center = (self.width // 2, self.height // 2 + i * (btnH + gap))
            self.pause_buttons[key] = rect

            hover = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, 'gray35' if hover else 'gray20', rect, border_radius=8)
            pygame.draw.rect(surface, 'lightgoldenrod1', rect, width=2, border_radius=8)
            
            text = self.font_pause_button.render(label, True, 'whitesmoke')
            surface.blit(text, text.get_rect(center=rect.center))

    def click(self, pos):
        for btn, rect in self.pause_buttons.items():
            if(rect.collidepoint(pos)):
                return btn
        return None

    def update(self):
        pass