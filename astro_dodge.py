import pygame
import random
import sys

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
GRAY = (100, 100, 100)

GAME_NAME = "Astro Dodge"

class GameState:
    MENU = 0
    PLAYING = 1
    GAME_OVER = 2

class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.randint(1, 3)
        self.speed = random.uniform(0.5, 2)
        self.brightness = random.randint(100, 255)
    
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)
    
    def draw(self, screen):
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)

class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 100
        self.speed = 6
        self.color = CYAN
    
    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        
        if self.x < 0:
            self.x = 0
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
        if self.y < 0:
            self.y = 0
        if self.y > SCREEN_HEIGHT - self.height:
            self.y = SCREEN_HEIGHT - self.height
    
    def draw(self, screen):
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width // 4, self.y + self.height - 10),
            (self.x + self.width // 2, self.y + self.height - 5),
            (self.x + self.width * 3 // 4, self.y + self.height - 10),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        flame_points = [
            (self.x + self.width // 4, self.y + self.height - 10),
            (self.x + self.width // 2, self.y + self.height + 15),
            (self.x + self.width * 3 // 4, self.y + self.height - 10)
        ]
        pygame.draw.polygon(screen, ORANGE, flame_points)
        pygame.draw.polygon(screen, YELLOW, [
            (self.x + self.width // 3, self.y + self.height - 10),
            (self.x + self.width // 2, self.y + self.height + 8),
            (self.x + self.width * 2 // 3, self.y + self.height - 10)
        ])
    
    def get_rect(self):
        return pygame.Rect(self.x + 10, self.y + 10, self.width - 20, self.height - 15)

class Enemy:
    def __init__(self):
        self.size = random.randint(20, 50)
        self.x = random.randint(0, SCREEN_WIDTH - self.size)
        self.y = -self.size
        self.speed = random.uniform(2, 5)
        self.color = GRAY
        self.vertices = self._generate_vertices()
        self.rotation = 0
        self.rotation_speed = random.uniform(-3, 3)
    
    def _generate_vertices(self):
        vertices = []
        num_vertices = random.randint(6, 10)
        for i in range(num_vertices):
            angle = (2 * 3.14159 * i) / num_vertices
            radius = self.size // 2 * random.uniform(0.7, 1.0)
            vx = radius * pygame.math.Vector2(1, 0).rotate_rad(angle).x
            vy = radius * pygame.math.Vector2(1, 0).rotate_rad(angle).y
            vertices.append((vx, vy))
        return vertices
    
    def update(self):
        self.y += self.speed
        self.rotation += self.rotation_speed
    
    def draw(self, screen):
        rotated_vertices = []
        for vx, vy in self.vertices:
            rotated = pygame.math.Vector2(vx, vy).rotate(self.rotation)
            rotated_vertices.append((
                self.x + self.size // 2 + rotated.x,
                self.y + self.size // 2 + rotated.y
            ))
        pygame.draw.polygon(screen, self.color, rotated_vertices)
        pygame.draw.polygon(screen, (150, 150, 150), rotated_vertices, 2)
    
    def get_rect(self):
        return pygame.Rect(self.x + 5, self.y + 5, self.size - 10, self.size - 10)
    
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT + self.size

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_NAME)
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        self.state = GameState.MENU
        self.player = None
        self.enemies = []
        self.stars = []
        self.score = 0
        self.high_score = 0
        self.enemy_spawn_timer = 0
        self.enemy_spawn_rate = 60
        self.difficulty_timer = 0
        
        self._init_stars()
    
    def _init_stars(self):
        for _ in range(100):
            self.stars.append(Star())
    
    def reset_game(self):
        self.player = Player()
        self.enemies = []
        self.score = 0
        self.enemy_spawn_timer = 0
        self.enemy_spawn_rate = 60
        self.difficulty_timer = 0
        self.state = GameState.PLAYING
    
    def spawn_enemy(self):
        self.enemies.append(Enemy())
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.reset_game()
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.state = GameState.MENU
                    elif event.key == pygame.K_r:
                        self.reset_game()
        return True
    
    def update(self):
        for star in self.stars:
            star.update()
        
        if self.state != GameState.PLAYING:
            return
        
        keys = pygame.key.get_pressed()
        self.player.update(keys)
        
        self.score += 1
        
        self.difficulty_timer += 1
        if self.difficulty_timer >= 600:
            self.difficulty_timer = 0
            if self.enemy_spawn_rate > 20:
                self.enemy_spawn_rate -= 5
        
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_rate:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()
        
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
            elif self.player.get_rect().colliderect(enemy.get_rect()):
                if self.score > self.high_score:
                    self.high_score = self.score
                self.state = GameState.GAME_OVER
                break
    
    def draw_menu(self):
        title = self.font_large.render(GAME_NAME, True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("Space Dodge Game", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60))
        self.screen.blit(subtitle, subtitle_rect)
        
        start_text = self.font_small.render("Press SPACE or ENTER to Start", True, YELLOW)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(start_text, start_rect)
        
        controls = self.font_small.render("Controls: Arrow Keys or WASD to Move", True, WHITE)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(controls, controls_rect)
        
        if self.high_score > 0:
            high_score_text = self.font_small.render(f"High Score: {self.high_score}", True, YELLOW)
            high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 50))
            self.screen.blit(high_score_text, high_score_rect)
    
    def draw_playing(self):
        self.player.draw(self.screen)
        
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        high_score_text = self.font_small.render(f"High Score: {self.high_score}", True, YELLOW)
        self.screen.blit(high_score_text, (10, 45))
    
    def draw_game_over(self):
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(game_over_text, game_over_rect)
        
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(score_text, score_rect)
        
        if self.score >= self.high_score and self.score > 0:
            new_high = self.font_small.render("NEW HIGH SCORE!", True, YELLOW)
            new_high_rect = new_high.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(new_high, new_high_rect)
        
        restart_text = self.font_small.render("Press R to Restart or SPACE for Menu", True, CYAN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 30))
        self.screen.blit(restart_text, restart_rect)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        for star in self.stars:
            star.draw(self.screen)
        
        game_name = self.font_small.render(GAME_NAME, True, GRAY)
        self.screen.blit(game_name, (SCREEN_WIDTH - 150, 10))
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_playing()
        elif self.state == GameState.GAME_OVER:
            self.draw_playing()
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
