"""
Astro Dodge - 太空躲避游戏
一款 2D 动作躲避类小游戏，玩家控制飞船躲避陨石，尽可能长时间生存。
"""

import pygame
import random
import math
from enum import Enum, auto
from dataclasses import dataclass

# 初始化 Pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (64, 64, 64)
COLOR_BLUE = (100, 150, 255)
COLOR_CYAN = (0, 255, 255)
COLOR_RED = (255, 80, 80)
COLOR_ORANGE = (255, 150, 50)
COLOR_YELLOW = (255, 255, 100)
COLOR_GREEN = (100, 255, 100)


class GameState(Enum):
    """游戏状态枚举"""
    MENU = auto()
    PLAYING = auto()
    GAME_OVER = auto()


@dataclass
class Star:
    """背景星星类"""
    x: float
    y: float
    size: float
    speed: float
    brightness: int


class Player:
    """玩家飞船类"""
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.speed = 5
        self.color = COLOR_CYAN
        self.engine_glow = 0
        self.engine_direction = 1
    
    def move(self, keys, screen_width: int, screen_height: int):
        """根据键盘输入移动玩家"""
        dx, dy = 0, 0
        
        # WASD 和方向键控制
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed
        
        # 更新位置
        self.x += dx
        self.y += dy
        
        # 边界限制
        half_width = self.width // 2
        half_height = self.height // 2
        self.x = max(half_width, min(screen_width - half_width, self.x))
        self.y = max(half_height, min(screen_height - half_height, self.y))
        
        # 引擎光效动画
        self.engine_glow += 0.2 * self.engine_direction
        if self.engine_glow > 1 or self.engine_glow < 0:
            self.engine_direction *= -1
    
    def get_rect(self):
        """获取玩家碰撞矩形"""
        half_width = self.width // 2
        half_height = self.height // 2
        return pygame.Rect(
            self.x - half_width,
            self.y - half_height,
            self.width,
            self.height
        )
    
    def draw(self, screen):
        """绘制玩家飞船"""
        # 计算飞船顶点（三角形）
        half_width = self.width // 2
        half_height = self.height // 2
        
        # 飞船主体 - 三角形
        points = [
            (self.x, self.y - half_height),  # 顶点
            (self.x - half_width, self.y + half_height),  # 左下
            (self.x + half_width, self.y + half_height),  # 右下
        ]
        
        # 绘制引擎火焰
        flame_height = 15 + int(10 * self.engine_glow)
        flame_points = [
            (self.x - 10, self.y + half_height - 5),
            (self.x, self.y + half_height + flame_height),
            (self.x + 10, self.y + half_height - 5),
        ]
        flame_color = (255, 100 + int(100 * self.engine_glow), 0)
        pygame.draw.polygon(screen, flame_color, flame_points)
        
        # 绘制飞船主体
        pygame.draw.polygon(screen, self.color, points)
        pygame.draw.polygon(screen, COLOR_WHITE, points, 2)
        
        # 绘制驾驶舱
        cockpit_rect = pygame.Rect(self.x - 8, self.y - 5, 16, 20)
        pygame.draw.ellipse(screen, COLOR_BLUE, cockpit_rect)
        pygame.draw.ellipse(screen, COLOR_WHITE, cockpit_rect, 1)


class Enemy:
    """陨石敌人类"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.radius = random.randint(15, 35)
        self.x = random.randint(self.radius, screen_width - self.radius)
        self.y = -self.radius - random.randint(10, 100)
        self.speed_y = random.uniform(2, 5)
        self.speed_x = random.uniform(-1, 1)
        self.rotation = 0
        self.rotation_speed = random.uniform(-3, 3)
        self.color = random.choice([COLOR_GRAY, COLOR_DARK_GRAY, COLOR_ORANGE])
        self.vertices = self._generate_vertices()
    
    def _generate_vertices(self):
        """生成不规则陨石形状顶点"""
        vertices = []
        num_points = random.randint(6, 10)
        for i in range(num_points):
            angle = (2 * math.pi * i) / num_points
            # 添加随机变化使形状不规则
            r = self.radius * random.uniform(0.7, 1.0)
            x = math.cos(angle) * r
            y = math.sin(angle) * r
            vertices.append((x, y))
        return vertices
    
    def update(self):
        """更新陨石位置和旋转"""
        self.y += self.speed_y
        self.x += self.speed_x
        self.rotation += self.rotation_speed
    
    def is_off_screen(self, screen_height: int):
        """检查陨石是否离开屏幕"""
        return self.y > screen_height + self.radius
    
    def get_rect(self):
        """获取陨石碰撞矩形"""
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        """绘制陨石"""
        # 旋转变换
        import math
        cos_r = math.cos(math.radians(self.rotation))
        sin_r = math.sin(math.radians(self.rotation))
        
        rotated_vertices = []
        for vx, vy in self.vertices:
            rx = vx * cos_r - vy * sin_r + self.x
            ry = vx * sin_r + vy * cos_r + self.y
            rotated_vertices.append((rx, ry))
        
        # 绘制陨石主体
        pygame.draw.polygon(screen, self.color, rotated_vertices)
        pygame.draw.polygon(screen, COLOR_DARK_GRAY, rotated_vertices, 2)
        
        # 绘制陨石表面纹理（小凹坑）
        for i in range(3):
            offset_angle = random.uniform(0, 2 * math.pi)
            offset_dist = random.uniform(0, self.radius * 0.5)
            crater_x = self.x + math.cos(offset_angle) * offset_dist
            crater_y = self.y + math.sin(offset_angle) * offset_dist
            crater_size = random.randint(2, 5)
            pygame.draw.circle(screen, COLOR_DARK_GRAY, (int(crater_x), int(crater_y)), crater_size)


class Game:
    """游戏主类"""
    
    def __init__(self):
        # 初始化屏幕
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Astro Dodge - 太空躲避")
        
        # 初始化时钟
        self.clock = pygame.time.Clock()
        
        # 初始化字体 - 使用系统字体支持中文
        self.font_large = pygame.font.SysFont("simhei", 72)
        self.font_medium = pygame.font.SysFont("simhei", 48)
        self.font_small = pygame.font.SysFont("simhei", 36)
        self.font_tiny = pygame.font.SysFont("simhei", 24)
        
        # 游戏状态
        self.state = GameState.MENU
        self.score = 0
        self.high_score = 0
        
        # 游戏对象
        self.player = None
        self.enemies = []
        self.stars = []
        
        # 生成背景星星
        self._init_stars()
        
        # 敌人生成计时器
        self.enemy_spawn_timer = 0
        self.enemy_spawn_delay = 60  # 帧数
        self.difficulty_multiplier = 1.0
    
    def _init_stars(self):
        """初始化背景星星"""
        for _ in range(100):
            star = Star(
                x=random.uniform(0, SCREEN_WIDTH),
                y=random.uniform(0, SCREEN_HEIGHT),
                size=random.uniform(1, 3),
                speed=random.uniform(0.5, 2),
                brightness=random.randint(100, 255)
            )
            self.stars.append(star)
    
    def _update_stars(self):
        """更新背景星星"""
        for star in self.stars:
            star.y += star.speed
            if star.y > SCREEN_HEIGHT:
                star.y = 0
                star.x = random.uniform(0, SCREEN_WIDTH)
    
    def _draw_stars(self):
        """绘制背景星星"""
        for star in self.stars:
            color = (star.brightness, star.brightness, star.brightness)
            pygame.draw.circle(self.screen, color, (int(star.x), int(star.y)), int(star.size))
    
    def _spawn_enemy(self):
        """生成新敌人"""
        enemy = Enemy(SCREEN_WIDTH, SCREEN_HEIGHT)
        # 根据难度增加速度
        enemy.speed_y *= self.difficulty_multiplier
        self.enemies.append(enemy)
    
    def _check_collision(self):
        """检查玩家与敌人的碰撞"""
        player_rect = self.player.get_rect()
        # 缩小碰撞框使游戏更公平
        player_rect.inflate_ip(-10, -10)
        
        for enemy in self.enemies:
            enemy_rect = enemy.get_rect()
            enemy_rect.inflate_ip(-5, -5)
            if player_rect.colliderect(enemy_rect):
                return True
        return False
    
    def _reset_game(self):
        """重置游戏状态"""
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.enemies = []
        self.score = 0
        self.enemy_spawn_timer = 0
        self.enemy_spawn_delay = 60
        self.difficulty_multiplier = 1.0
    
    def _handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self._reset_game()
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self._reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
        
        return True
    
    def _update(self):
        """更新游戏逻辑"""
        if self.state == GameState.PLAYING:
            # 获取键盘状态
            keys = pygame.key.get_pressed()
            
            # 更新玩家
            self.player.move(keys, SCREEN_WIDTH, SCREEN_HEIGHT)
            
            # 更新背景星星
            self._update_stars()
            
            # 生成敌人
            self.enemy_spawn_timer += 1
            if self.enemy_spawn_timer >= self.enemy_spawn_delay:
                self._spawn_enemy()
                self.enemy_spawn_timer = 0
                # 逐渐增加难度
                self.enemy_spawn_delay = max(20, self.enemy_spawn_delay - 1)
                self.difficulty_multiplier += 0.01
            
            # 更新敌人
            for enemy in self.enemies[:]:
                enemy.update()
                if enemy.is_off_screen(SCREEN_HEIGHT):
                    self.enemies.remove(enemy)
                    self.score += 10  # 躲避陨石得分
            
            # 检查碰撞
            if self._check_collision():
                if self.score > self.high_score:
                    self.high_score = self.score
                self.state = GameState.GAME_OVER
            
            # 生存得分
            self.score += 1
    
    def _draw_menu(self):
        """绘制菜单界面"""
        self.screen.fill(COLOR_BLACK)
        self._draw_stars()

        # 游戏名称 - Astro Dodge (英文大标题)
        title = self.font_large.render("ASTRO DODGE", True, COLOR_CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 - 30))
        self.screen.blit(title, title_rect)

        # 游戏名称 - 中文副标题
        subtitle = self.font_medium.render("太空躲避", True, COLOR_WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 40))
        self.screen.blit(subtitle, subtitle_rect)

        # 操作说明
        instructions = [
            "使用 WASD 或方向键控制飞船移动",
            "躲避从天而降的陨石",
            "生存时间越长，得分越高",
        ]
        y_offset = SCREEN_HEIGHT // 2 + 20
        for instruction in instructions:
            text = self.font_small.render(instruction, True, COLOR_GRAY)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 40

        # 开始提示
        start_text = self.font_medium.render("按空格键开始游戏", True, COLOR_GREEN)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 80))
        self.screen.blit(start_text, start_rect)

        # 最高分
        if self.high_score > 0:
            high_score_text = self.font_small.render(f"最高分: {self.high_score}", True, COLOR_YELLOW)
            high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
            self.screen.blit(high_score_text, high_score_rect)
    
    def _draw_playing(self):
        """绘制游戏进行界面"""
        self.screen.fill(COLOR_BLACK)
        self._draw_stars()

        # 绘制敌人
        for enemy in self.enemies:
            enemy.draw(self.screen)

        # 绘制玩家
        self.player.draw(self.screen)

        # 绘制游戏名称 Astro Dodge（左上角，分数下方）
        game_name = self.font_tiny.render("ASTRO DODGE", True, COLOR_CYAN)
        self.screen.blit(game_name, (20, 10))

        # 绘制分数
        score_text = self.font_small.render(f"得分: {self.score}", True, COLOR_WHITE)
        self.screen.blit(score_text, (20, 40))

        # 绘制难度指示
        diff_text = self.font_small.render(f"难度: {self.difficulty_multiplier:.1f}x", True, COLOR_GRAY)
        self.screen.blit(diff_text, (20, 75))
    
    def _draw_game_over(self):
        """绘制游戏结束界面"""
        # 先绘制游戏画面（半透明覆盖）
        self._draw_playing()
        
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 游戏名称 Astro Dodge
        game_name = self.font_small.render("ASTRO DODGE", True, COLOR_CYAN)
        game_name_rect = game_name.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        self.screen.blit(game_name, game_name_rect)

        # 游戏结束文字
        game_over = self.font_large.render("游戏结束", True, COLOR_RED)
        game_over_rect = game_over.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 20))
        self.screen.blit(game_over, game_over_rect)

        # 最终得分
        score_text = self.font_medium.render(f"最终得分: {self.score}", True, COLOR_WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)

        # 最高分
        if self.score >= self.high_score:
            new_record = self.font_small.render("★ 新纪录! ★", True, COLOR_YELLOW)
            new_record_rect = new_record.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
            self.screen.blit(new_record, new_record_rect)
        else:
            high_score_text = self.font_small.render(f"最高分: {self.high_score}", True, COLOR_YELLOW)
            high_score_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
            self.screen.blit(high_score_text, high_score_rect)

        # 重新开始提示
        restart_text = self.font_small.render("空格键: 重新开始 | ESC: 返回菜单", True, COLOR_GREEN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3 + 60))
        self.screen.blit(restart_text, restart_rect)
    
    def _draw(self):
        """根据当前状态绘制画面"""
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_playing()
        elif self.state == GameState.GAME_OVER:
            self._draw_game_over()
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """游戏主循环"""
        running = True
        
        while running:
            # 处理事件
            running = self._handle_events()
            
            # 更新游戏逻辑
            self._update()
            
            # 绘制画面
            self._draw()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出游戏
        pygame.quit()


def main():
    """程序入口"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
