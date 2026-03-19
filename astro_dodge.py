import pygame
import sys
import random
from enum import Enum

# 游戏状态枚举
class GameState(Enum):
    MENU = 1
    PLAYING = 2
    GAME_OVER = 3

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 128, 255)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)

# 窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

class Player:
    def __init__(self):
        self.width = 50
        self.height = 30
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 80
        self.speed = 5
        self.color = BLUE
    
    def move(self, keys):
        # 键盘控制移动
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        
        # 边界检测
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
    
    def draw(self, screen):
        # 绘制飞船（三角形）
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, self.color, points)
        # 绘制火焰效果
        pygame.draw.rect(screen, RED, (self.x + self.width//2 - 5, self.y + self.height, 10, 10))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Enemy:
    def __init__(self):
        self.size = random.randint(20, 50)
        self.x = random.randint(0, SCREEN_WIDTH - self.size)
        self.y = -self.size
        self.speed = random.randint(3, 7)
        self.color = (random.randint(100, 200), random.randint(50, 150), 0)
        self.rotation = 0
        self.rotation_speed = random.randint(-3, 3)
    
    def update(self):
        self.y += self.speed
        self.rotation += self.rotation_speed
    
    def draw(self, screen):
        # 绘制陨石（圆形）
        rect = pygame.Rect(self.x, self.y, self.size, self.size)
        pygame.draw.ellipse(screen, self.color, rect)
        # 添加陨石纹理效果
        pygame.draw.ellipse(screen, (self.color[0]//2, self.color[1]//2, 0), 
                           (self.x + self.size//4, self.y + self.size//4, 
                            self.size//2, self.size//2))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Astro Dodge")
        self.clock = pygame.time.Clock()
        
        # 尝试加载字体，如果失败使用系统默认字体
        try:
            self.font_large = pygame.font.Font(None, 74)
            self.font_medium = pygame.font.Font(None, 48)
            self.font_small = pygame.font.Font(None, 36)
        except:
            self.font_large = pygame.font.SysFont(None, 74)
            self.font_medium = pygame.font.SysFont(None, 48)
            self.font_small = pygame.font.SysFont(None, 36)
        
        self.state = GameState.MENU
        self.player = None
        self.enemies = []
        self.score = 0
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 30  # 帧
    
    def reset_game(self):
        self.player = Player()
        self.enemies = []
        self.score = 0
        self.enemy_spawn_timer = 0
    
    def spawn_enemy(self):
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemies.append(Enemy())
            self.enemy_spawn_timer = 0
            # 逐渐增加难度
            if self.enemy_spawn_interval > 10:
                self.enemy_spawn_interval -= 0.1
    
    def check_collisions(self):
        player_rect = self.player.get_rect()
        for enemy in self.enemies:
            if player_rect.colliderect(enemy.get_rect()):
                return True
        return False
    
    def update_enemies(self):
        # 更新陨石位置并移除屏幕外的陨石
        self.enemies = [enemy for enemy in self.enemies if not enemy.is_off_screen()]
        for enemy in self.enemies:
            enemy.update()
    
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # 绘制标题
        title_text = self.font_large.render("ASTRO DODGE", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//3))
        self.screen.blit(title_text, title_rect)
        
        # 绘制开始提示
        start_text = self.font_medium.render("Press SPACE to Start", True, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(start_text, start_rect)
        
        # 绘制控制说明
        controls_text = self.font_small.render("Use Arrow Keys or WASD to Move", True, GRAY)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT * 2//3))
        self.screen.blit(controls_text, controls_rect)
    
    def draw_playing(self):
        # 绘制背景
        self.screen.fill(BLACK)
        # 绘制星星背景
        for _ in range(50):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            pygame.draw.circle(self.screen, WHITE, (x, y), 1)
        
        # 绘制游戏名称
        title_text = self.font_small.render("Astro Dodge", True, YELLOW)
        self.screen.blit(title_text, (SCREEN_WIDTH - 150, 10))
        
        # 绘制玩家和敌人
        self.player.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # 绘制分数
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
    
    def draw_game_over(self):
        self.screen.fill(BLACK)
        
        # 绘制游戏名称
        title_text = self.font_medium.render("Astro Dodge", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//5))
        self.screen.blit(title_text, title_rect)
        
        # 绘制游戏结束文字
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//3))
        self.screen.blit(game_over_text, game_over_rect)
        
        # 绘制最终得分
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(score_text, score_rect)
        
        # 绘制重新开始提示
        restart_text = self.font_small.render("Press SPACE to Restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT * 2//3))
        self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        running = True
        
        while running:
            self.clock.tick(FPS)
            
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.state == GameState.MENU:
                            self.reset_game()
                            self.state = GameState.PLAYING
                        elif self.state == GameState.GAME_OVER:
                            self.state = GameState.MENU
                    elif event.key == pygame.K_ESCAPE:
                        running = False
            
            # 状态更新
            if self.state == GameState.PLAYING:
                keys = pygame.key.get_pressed()
                self.player.move(keys)
                self.spawn_enemy()
                self.update_enemies()
                self.score += 1  # 每帧增加分数
                
                # 碰撞检测
                if self.check_collisions():
                    self.state = GameState.GAME_OVER
            
            # 渲染
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.PLAYING:
                self.draw_playing()
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()