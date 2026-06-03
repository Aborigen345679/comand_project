import pygame
import random
import sys
import os
import math

# Инициализация Pygame и микшера для звука
pygame.init()
pygame.mixer.init()

# Получаем размеры экрана
info = pygame.display.Info()
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h

# Константы с увеличенными размерами в 3 раза
SCALE_FACTOR = 3
GRID_SIZE = 20 * SCALE_FACTOR  # Было 20, теперь 60
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
FPS = 10

# Цвета (используются, если изображения не загружены)
BACKGROUND = (15, 56, 15)
GRID_COLOR = (20, 80, 20)
SNAKE_HEAD_COLOR = (50, 168, 82)
SNAKE_BODY_COLOR = (40, 140, 70)
FOOD_COLOR = (220, 65, 50)
MINE_COLOR = (255, 0, 0)
PLANE_COLOR = (100, 100, 100)
EXPLOSION_COLOR = (255, 100, 0)
TEXT_COLOR = (255, 255, 255)
BORDER_COLOR = (10, 40, 10)
METEOR_COLOR = (169, 169, 169)
METEOR_TRAIL_COLOR = (255, 140, 0)
CLOSE_BUTTON_COLOR = (220, 60, 60)
CLOSE_BUTTON_HOVER_COLOR = (255, 80, 80)
CLOSE_BUTTON_TEXT_COLOR = (255, 255, 255)

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class SoundManager:
    """Класс для управления звуком и музыкой"""
    
    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        self.music_volume = 0.5
        self.sound_volume = 0.7
        
    def load_music(self, music_path):
        """Загружает и запускает фоновую музыку"""
        try:
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(self.music_volume)
                pygame.mixer.music.play(-1)
                self.music_playing = True
                print(f"✅ Фоновая музыка загружена: {music_path}")
                return True
            else:
                print(f"❌ Файл музыки не найден: {music_path}")
                return False
        except Exception as e:
            print(f"❌ Ошибка загрузки музыки: {e}")
            return False
    
    def load_sound(self, name, sound_path):
        """Загружает звуковой эффект"""
        try:
            if os.path.exists(sound_path):
                self.sounds[name] = pygame.mixer.Sound(sound_path)
                self.sounds[name].set_volume(self.sound_volume)
                print(f"✅ Звук '{name}' загружен: {sound_path}")
                return True
            else:
                print(f"❌ Файл звука не найден: {sound_path}")
                return False
        except Exception as e:
            print(f"❌ Ошибка загрузки звука: {e}")
            return False
    
    def play_sound(self, name):
        """Воспроизводит звуковой эффект"""
        if name in self.sounds:
            self.sounds[name].play()
    
    def toggle_music(self):
        """Включение/выключение музыки"""
        if self.music_playing:
            pygame.mixer.music.pause()
            self.music_playing = False
        else:
            pygame.mixer.music.unpause()
            self.music_playing = True
    
    def set_music_volume(self, volume):
        """Устанавливает громкость музыки"""
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
    
    def set_sound_volume(self, volume):
        """Устанавливает громкость звуков"""
        self.sound_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.sound_volume)

class AssetManager:
    """Класс для загрузки и управления изображениями"""
    
    def __init__(self):
        self.images = {}
        self.use_images = True
        
    def load_image(self, name, path, default_color=None, size=None):
        """Загружает изображение или создает цветной квадрат, если изображение не найдено"""
        try:
            image = pygame.image.load(path).convert_alpha()
            if size:
                image = pygame.transform.scale(image, size)
            else:
                # Увеличиваем размер в SCALE_FACTOR раз
                image = pygame.transform.scale(image, (GRID_SIZE, GRID_SIZE))
            self.images[name] = image
            print(f"✅ Изображение '{name}' загружено: {path}")
            return True
        except:
            print(f"❌ Не удалось загрузить изображение: {path}")
            print("   Используются стандартные цвета")
            self.use_images = False
            if default_color:
                if size:
                    surface = pygame.Surface(size, pygame.SRCALPHA)
                else:
                    # Увеличиваем размер в SCALE_FACTOR раз
                    surface = pygame.Surface((GRID_SIZE, GRID_SIZE), pygame.SRCALPHA)
                surface.fill(default_color)
                self.images[name] = surface
                return True
            return False
    
    def get_image(self, name):
        """Возвращает изображение по имени"""
        return self.images.get(name, None)
    
    def load_all_assets(self):
        """Загружает все необходимые изображения"""
        if not os.path.exists("snake_assets"):
            os.makedirs("snake_assets")
            print("\n" + "="*60)
            print("📁 СОЗДАНА ПАПКА 'snake_assets'")
            print("="*60)
            print("Добавьте в нее свои изображения (PNG или JPG):")
            print("1. snake_head.png    - голова змейки")
            print("2. snake_body.png    - тело змейки") 
            print("3. food.png          - еда")
            print("4. meteor.png        - метеорит")
            print("5. plane.png         - самолет")
            print("6. mine.png          - мина")
            print("7. background.jpg    - фон игры")
            print("\nРАЗМЕРЫ УВЕЛИЧЕНЫ В 3 РАЗА:")
            print(f"- Змейка, еда, мина: {GRID_SIZE}x{GRID_SIZE} пикселей")
            print(f"- Метеорит: {GRID_SIZE*2}x{GRID_SIZE*2} пикселей")
            print(f"- Самолет: {GRID_SIZE*4}x{GRID_SIZE*2} пикселей")
            print(f"- Фон: {SCREEN_WIDTH}x{SCREEN_HEIGHT} пикселей (весь экран)")
            print("="*60 + "\n")
        
        assets_loaded = True
        
        # Голова змейки (увеличена в 3 раза)
        if not self.load_image("snake_head", "snake_assets/snake_head.png", SNAKE_HEAD_COLOR):
            assets_loaded = False
        
        # Тело змейки (увеличено в 3 раза)
        if not self.load_image("snake_body", "snake_assets/snake_body.png", SNAKE_BODY_COLOR):
            assets_loaded = False
        
        # Еда (увеличена в 3 раза)
        if not self.load_image("food", "snake_assets/food.png", FOOD_COLOR):
            assets_loaded = False
        
        # Метеорит (увеличена в 3 раза)
        meteor_size = (GRID_SIZE * 2, GRID_SIZE * 2)
        if not self.load_image("meteor", "snake_assets/meteor.png", METEOR_COLOR, meteor_size):
            assets_loaded = False
        
        # Самолет (увеличена в 3 раза)
        plane_size = (GRID_SIZE * 4, GRID_SIZE * 2)
        if not self.load_image("plane", "snake_assets/plane.png", PLANE_COLOR, plane_size):
            assets_loaded = False
        
        # Мина (увеличена в 3 раза)
        mine_size = (GRID_SIZE, GRID_SIZE)
        if not self.load_image("mine", "snake_assets/mine.png", MINE_COLOR, mine_size):
            assets_loaded = False
        
        # Фон (на весь экран)
        try:
            background = pygame.image.load("snake_assets/background.jpg").convert()
            background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self.images["background"] = background
            print("✅ Фоновое изображение загружено (весь экран)")
        except:
            print("❌ Фоновое изображение не найдено, используется цветной фон")
            self.images["background"] = None
        
        return assets_loaded

class CloseButton:
    """Класс для кнопки закрытия игры"""
    
    def __init__(self, screen_width):
        self.width = 120  # Ширина кнопки
        self.height = 50  # Высота кнопки
        self.x = screen_width - self.width - 20  # Отступ справа 20px
        self.y = 20  # Отступ сверху 20px
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.hovered = False
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        
    def update(self, mouse_pos):
        """Обновляет состояние кнопки (наведение мыши)"""
        self.hovered = self.rect.collidepoint(mouse_pos)
        
    def draw(self, surface):
        """Рисует кнопку на экране"""
        # Цвет кнопки зависит от наведения мыши
        color = CLOSE_BUTTON_HOVER_COLOR if self.hovered else CLOSE_BUTTON_COLOR
        
        # Рисуем прямоугольник кнопки с закругленными углами
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        
        # Рисуем обводку кнопки
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 3, border_radius=10)
        
        # Рисуем текст "ЗАКРЫТЬ"
        text = self.font.render("ЗАКРЫТЬ", True, CLOSE_BUTTON_TEXT_COLOR)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)
        
        # Рисуем крестик внутри кнопки (опционально)
        cross_size = 15
        # Вертикальная линия крестика
        pygame.draw.line(surface, CLOSE_BUTTON_TEXT_COLOR,
                        (self.rect.centerx - cross_size//2, self.rect.centery - cross_size//2),
                        (self.rect.centerx + cross_size//2, self.rect.centery + cross_size//2), 3)
        # Горизонтальная линия крестика
        pygame.draw.line(surface, CLOSE_BUTTON_TEXT_COLOR,
                        (self.rect.centerx - cross_size//2, self.rect.centery + cross_size//2),
                        (self.rect.centerx + cross_size//2, self.rect.centery - cross_size//2), 3)
        
    def is_clicked(self, mouse_pos, mouse_pressed):
        """Проверяет, была ли кнопка нажата"""
        return self.hovered and mouse_pressed[0]

class Mine:
    """Класс для мины, которую сбрасывает самолет"""
    
    def __init__(self, x, y, asset_manager):
        self.x = x
        self.y = y
        self.asset_manager = asset_manager
        self.active = True
        self.exploding = False
        self.explosion_radius = 0
        self.explosion_max_radius = GRID_SIZE * 2
        self.explosion_growth = 2
        self.blink_timer = 0
        self.blink_speed = 10
    
    def update(self):
        """Обновляет состояние мины"""
        if self.exploding:
            self.explosion_radius += self.explosion_growth
            if self.explosion_radius >= self.explosion_max_radius:
                self.active = False
                return False
            return True
        
        # Мигание мины
        self.blink_timer = (self.blink_timer + 1) % 20
        return True
    
    def explode(self):
        """Активирует взрыв мины"""
        self.exploding = True
    
    def check_collision(self, snake_head_pos):
        """Проверяет столкновение с головой змейки"""
        if not self.active or self.exploding:
            return False
        
        head_x, head_y = snake_head_pos
        head_rect = pygame.Rect(head_x * GRID_SIZE, head_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        
        mine_rect = pygame.Rect(self.x - GRID_SIZE//2, self.y - GRID_SIZE//2, GRID_SIZE, GRID_SIZE)
        
        return head_rect.colliderect(mine_rect)
    
    def draw(self, surface):
        """Рисует мину на экране"""
        if not self.active:
            return
        
        if self.exploding:
            # Рисуем взрыв
            if self.explosion_radius < self.explosion_max_radius:
                # Создаем поверхность для взрыва с альфа-каналом
                for radius in range(max(1, self.explosion_radius), max(1, self.explosion_radius - 8), -2):
                    if radius <= 0:
                        continue
                    
                    alpha = int(255 * (1 - radius / self.explosion_max_radius))
                    # Проверяем размер поверхности
                    surface_size = max(1, radius * 2)
                    try:
                        explosion_surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
                        color = (255, 50 + radius//2, 0, alpha)
                        pygame.draw.circle(explosion_surface, color, 
                                         (radius, radius), 
                                         radius, 2)
                        surface.blit(explosion_surface, 
                                   (int(self.x) - radius, int(self.y) - radius))
                    except:
                        # Если не удалось создать поверхность, рисуем без прозрачности
                        color = (255, 50 + radius//2, 0)
                        pygame.draw.circle(surface, color, 
                                         (int(self.x), int(self.y)), 
                                         radius, 2)
            return
        
        # Рисуем мину (мигающую)
        if self.blink_timer < 10:  # Видима только половину времени
            mine_image = self.asset_manager.get_image("mine")
            if mine_image and self.asset_manager.use_images:
                mine_rect = mine_image.get_rect(center=(int(self.x), int(self.y)))
                surface.blit(mine_image, mine_rect.topleft)
            else:
                # Рисуем цветную мину (увеличена в 3 раза)
                mine_rect = pygame.Rect(self.x - GRID_SIZE//2, self.y - GRID_SIZE//2, 
                                       GRID_SIZE, GRID_SIZE)
                pygame.draw.circle(surface, MINE_COLOR, (int(self.x), int(self.y)), GRID_SIZE//2)
                pygame.draw.circle(surface, (255, 255, 0), (int(self.x), int(self.y)), GRID_SIZE//4)
                
                # Рисуем символ опасности (увеличен в 3 раза)
                font_size = GRID_SIZE // 2
                if font_size > 0:
                    font = pygame.font.SysFont('Arial', font_size)
                    text = font.render("!", True, (255, 255, 255))
                    text_rect = text.get_rect(center=(int(self.x), int(self.y)))
                    surface.blit(text, text_rect)

class Plane:
    """Класс для самолета, который сбрасывает мины"""
    
    def __init__(self, asset_manager, sound_manager):
        self.asset_manager = asset_manager
        self.sound_manager = sound_manager
        self.reset()
        self.bomb_cooldown = 0
        self.bomb_interval = 90
        self.contrails = []
    
    def reset(self):
        """Сбрасывает состояние самолета"""
        self.x = -100
        self.y = random.randint(50, 150)
        self.speed = random.uniform(3, 6)  # Увеличиваем скорость для полного экрана
        self.direction = 1
        self.active = True
        self.bomb_cooldown = random.randint(30, 60)
        self.contrails = []
    
    def update(self, mines):
        """Обновляет состояние самолета и сбрасывает мины"""
        if not self.active:
            return False
        
        # Двигаем самолет
        self.x += self.speed * self.direction
        
        # Добавляем след
        self.contrails.append((self.x - GRID_SIZE, self.y + GRID_SIZE//2))
        if len(self.contrails) > 20:
            self.contrails.pop(0)
        
        # Проверяем, улетел ли самолет за пределы экрана
        if self.direction == 1 and self.x > SCREEN_WIDTH + 100:
            self.reset()
        elif self.direction == -1 and self.x < -100:
            self.x = SCREEN_WIDTH + 100
            self.direction = -1
        
        # Сбрасываем мины
        if self.bomb_cooldown > 0:
            self.bomb_cooldown -= 1
        else:
            # Сбрасываем мину
            if random.random() < 0.3:
                mine_x = self.x + random.randint(-GRID_SIZE*2, GRID_SIZE*2)
                mine_y = random.randint(SCREEN_HEIGHT // 2, SCREEN_HEIGHT - GRID_SIZE)
                mines.append(Mine(mine_x, mine_y, self.asset_manager))
                if "bomb_drop" in self.sound_manager.sounds:
                    self.sound_manager.play_sound("bomb_drop")
            
            self.bomb_cooldown = self.bomb_interval
        
        return True
    
    def draw(self, surface):
        """Рисует самолет на экране"""
        if not self.active:
            return
        
        # Рисуем след
        for i, (contrail_x, contrail_y) in enumerate(self.contrails):
            alpha = int(100 * (i / len(self.contrails)))
            size = int(GRID_SIZE * (i / len(self.contrails)) * 0.5)
            if size > 0:
                try:
                    contrail_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(contrail_surface, (255, 255, 255, alpha), 
                                     (size, size), size)
                    surface.blit(contrail_surface, (int(contrail_x) - size, int(contrail_y) - size))
                except:
                    # Если не удалось создать поверхность, пропускаем
                    pass
        
        # Рисуем самолет
        plane_image = self.asset_manager.get_image("plane")
        if plane_image and self.asset_manager.use_images:
            if self.direction == -1:
                plane_image = pygame.transform.flip(plane_image, True, False)
            
            plane_rect = plane_image.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(plane_image, plane_rect.topleft)
        else:
            # Рисуем цветной самолет (увеличен в 3 раза)
            plane_width = GRID_SIZE * 4
            plane_height = GRID_SIZE * 2
            plane_rect = pygame.Rect(self.x - plane_width//2, self.y - plane_height//2, 
                                   plane_width, plane_height)
            pygame.draw.ellipse(surface, PLANE_COLOR, plane_rect)
            
            wing_rect = pygame.Rect(self.x - plane_width//2 - GRID_SIZE//2, self.y - GRID_SIZE//4, 
                                  plane_width + GRID_SIZE, GRID_SIZE//2)
            pygame.draw.rect(surface, PLANE_COLOR, wing_rect)
            
            tail_points = [
                (self.x - plane_width//3, self.y),
                (self.x - plane_width//2, self.y - plane_height//2),
                (self.x - plane_width//2, self.y + plane_height//2)
            ]
            pygame.draw.polygon(surface, PLANE_COLOR, tail_points)
            
            for i in range(3):
                window_x = self.x - plane_width//4 + i * GRID_SIZE
                window_size = GRID_SIZE//2
                window_rect = pygame.Rect(window_x - window_size//2, self.y - window_size//2, 
                                        window_size, window_size)
                pygame.draw.ellipse(surface, (100, 200, 255), window_rect)

class Meteor:
    def __init__(self, asset_manager, sound_manager):
        self.asset_manager = asset_manager
        self.sound_manager = sound_manager
        self.reset()
        self.rotation = 0
        self.rotation_speed = random.uniform(-5, 5)
        self.trail = []
        self.trail_length = 10
        self.exploding = False
        self.explosion_radius = 0
        self.explosion_max_radius = GRID_SIZE * 3
        self.explosion_growth = 3
        self.explosion_particles = []
        
    def reset(self):
        self.x = random.randint(-GRID_SIZE * 2, SCREEN_WIDTH + GRID_SIZE * 2)
        self.y = random.randint(-100, -50)
        self.target_x = random.randint(GRID_SIZE, SCREEN_WIDTH - GRID_SIZE)
        self.target_y = random.randint(SCREEN_HEIGHT // 2, SCREEN_HEIGHT - GRID_SIZE)
        self.speed_x = (self.target_x - self.x) / 60
        self.speed_y = 3  # Увеличиваем скорость падения
        self.gravity = 0.25  # Увеличиваем гравитацию
        self.active = True
        self.size = random.randint(GRID_SIZE, GRID_SIZE * 2)
        
    def update(self):
        if not self.active:
            return False
            
        if self.exploding:
            self.explosion_radius += self.explosion_growth
            if self.explosion_radius >= self.explosion_max_radius:
                self.active = False
                return True
                
            for particle in self.explosion_particles[:]:
                particle[0] += particle[2]
                particle[1] += particle[3]
                particle[4] -= 0.05
                if particle[4] <= 0:
                    self.explosion_particles.remove(particle)
                    
            return True
        
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.trail_length:
            self.trail.pop(0)
        
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += self.gravity
        self.rotation += self.rotation_speed
        
        if self.y >= self.target_y:
            self.explode()
            return True
            
        return True
    
    def explode(self):
        self.exploding = True
        if "explosion" in self.sound_manager.sounds:
            self.sound_manager.play_sound("explosion")
        
        for _ in range(30):  # Увеличиваем количество частиц
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(3, 12)  # Увеличиваем скорость частиц
            speed_x = math.cos(angle) * speed
            speed_y = math.sin(angle) * speed
            life = random.uniform(0.5, 1.5)
            self.explosion_particles.append([
                self.x, self.y, speed_x, speed_y, life,
                random.randint(200, 255),
                random.randint(100, 150),
                random.randint(0, 50)
            ])
    
    def check_collision(self, snake_head_pos):
        if not self.active or self.exploding:
            return False
            
        head_x, head_y = snake_head_pos
        head_rect = pygame.Rect(head_x * GRID_SIZE, head_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        
        meteor_rect = pygame.Rect(self.x - self.size//2, self.y - self.size//2, 
                                 self.size, self.size)
        
        if head_rect.colliderect(meteor_rect):
            self.explode()
            return True
            
        return False
    
    def draw(self, surface):
        if not self.active:
            return
            
        if self.exploding:
            if self.explosion_radius < self.explosion_max_radius:
                # Исправляем рисование взрыва с проверкой размера
                for radius in range(max(1, self.explosion_radius), max(1, self.explosion_radius - 10), -2):
                    if radius <= 0:
                        continue
                    
                    alpha = int(255 * (1 - radius / self.explosion_max_radius))
                    # Проверяем размер поверхности
                    surface_size = max(1, radius * 2)
                    try:
                        circle_surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
                        color = (255, 100 + radius//2, 0, alpha)
                        pygame.draw.circle(circle_surface, color, 
                                         (radius, radius), 
                                         radius, 2)
                        surface.blit(circle_surface, 
                                   (int(self.x) - radius, int(self.y) - radius))
                    except:
                        # Если не удалось создать поверхность, рисуем без прозрачности
                        color = (255, 100 + radius//2, 0)
                        pygame.draw.circle(surface, color, 
                                         (int(self.x), int(self.y)), 
                                         radius, 2)
            
            for particle in self.explosion_particles:
                x, y, _, _, life, r, g, b = particle
                if life <= 0:
                    continue
                    
                size = max(1, int(life * 6))  # Увеличиваем размер частиц
                alpha = int(life * 255)
                try:
                    particle_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(particle_surface, (r, g, b, alpha), (size, size), size)
                    surface.blit(particle_surface, (int(x) - size, int(y) - size))
                except:
                    # Если не удалось создать поверхность, рисуем без прозрачности
                    pygame.draw.circle(surface, (r, g, b), (int(x), int(y)), size)
            
            return
        
        # Рисуем след метеорита
        for i, (trail_x, trail_y) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)))
            trail_size = max(1, int(self.size * (i / len(self.trail)) * 0.5))
            try:
                trail_surface = pygame.Surface((trail_size * 2, trail_size * 2), pygame.SRCALPHA)
                pygame.draw.circle(trail_surface, (255, 140, 0, alpha), 
                                 (trail_size, trail_size), trail_size)
                surface.blit(trail_surface, (int(trail_x) - trail_size, int(trail_y) - trail_size))
            except:
                # Если не удалось создать поверхность, пропускаем
                pass
        
        # Рисуем метеорит
        meteor_image = self.asset_manager.get_image("meteor")
        if meteor_image and self.asset_manager.use_images:
            rotated_meteor = pygame.transform.rotate(meteor_image, self.rotation)
            meteor_rect = rotated_meteor.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(rotated_meteor, meteor_rect.topleft)
        else:
            meteor_rect = pygame.Rect(self.x - self.size//2, self.y - self.size//2, 
                                     self.size, self.size)
            pygame.draw.ellipse(surface, METEOR_COLOR, meteor_rect)
            
            for _ in range(8):  # Увеличиваем количество кратеров
                crater_x = self.x + random.randint(-self.size//3, self.size//3)
                crater_y = self.y + random.randint(-self.size//3, self.size//3)
                crater_size = random.randint(self.size//8, self.size//4)
                pygame.draw.circle(surface, (100, 100, 100), 
                                 (int(crater_x), int(crater_y)), 
                                 crater_size)

class Snake:
    def __init__(self, asset_manager, sound_manager):
        self.asset_manager = asset_manager
        self.sound_manager = sound_manager
        self.reset()
        
    def reset(self):
        self.length = 3
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.score = 0
        self.grow_pending = 2
        self.head_rotation = 0
        self.lives = 3
        self.invulnerable = False
        self.invulnerable_timer = 0
    
    def get_head_position(self):
        return self.positions[0]
    
    def turn(self, new_direction):
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction
            
            if new_direction == RIGHT:
                self.head_rotation = 0
            elif new_direction == LEFT:
                self.head_rotation = 180
            elif new_direction == UP:
                self.head_rotation = 90
            elif new_direction == DOWN:
                self.head_rotation = 270
    
    def move(self):
        head = self.get_head_position()
        x, y = self.direction
        new_x = (head[0] + x) % GRID_WIDTH
        new_y = (head[1] + y) % GRID_HEIGHT
        new_position = (new_x, new_y)
        
        # Уменьшаем таймер неуязвимости
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1
            if self.invulnerable_timer == 0:
                self.invulnerable = False
        
        # Проверка на столкновение с собой
        if new_position in self.positions[1:]:
            self.take_damage()
            return self.lives > 0
        
        self.positions.insert(0, new_position)
        
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.positions.pop()
            
        return True
    
    def grow(self):
        self.grow_pending += 1
        self.length += 1
        self.score += 10
        if "eat" in self.sound_manager.sounds:
            self.sound_manager.play_sound("eat")
    
    def take_damage(self):
        """Получение урона - теряем жизнь и становимся неуязвимыми на время"""
        if not self.invulnerable:
            self.lives -= 1
            self.invulnerable = True
            self.invulnerable_timer = 20
            
            # Уменьшаем змейку на 3 сегмента или до минимума
            segments_to_remove = min(3, len(self.positions) - 1)
            for _ in range(segments_to_remove):
                if len(self.positions) > 1:
                    self.positions.pop()
                    self.length -= 1
            
            # Штраф за урон
            self.score = max(0, self.score - 15)
            
            if self.lives <= 0:
                if "game_over" in self.sound_manager.sounds:
                    self.sound_manager.play_sound("game_over")
            else:
                if "explosion" in self.sound_manager.sounds:
                    self.sound_manager.play_sound("explosion")
            
            return True
        return False
    
    def draw(self, surface):
        for i, pos in enumerate(self.positions):
            rect = pygame.Rect(pos[0] * GRID_SIZE, pos[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            
            # Если змейка неуязвима - мигаем (прозрачность 50%)
            if self.invulnerable and (pygame.time.get_ticks() // 200) % 2 == 0:
                continue
            
            if i == 0:
                head_image = self.asset_manager.get_image("snake_head")
                if head_image and self.asset_manager.use_images:
                    rotated_head = pygame.transform.rotate(head_image, self.head_rotation)
                    head_rect = rotated_head.get_rect(center=rect.center)
                    surface.blit(rotated_head, head_rect.topleft)
                else:
                    # Рисуем увеличенную голову змейки
                    pygame.draw.rect(surface, SNAKE_HEAD_COLOR, rect)
                    pygame.draw.rect(surface, (SNAKE_HEAD_COLOR[0]-10, SNAKE_HEAD_COLOR[1]-10, SNAKE_HEAD_COLOR[2]-10), rect, 3)
                    self.draw_eyes(surface, rect)
            else:
                body_image = self.asset_manager.get_image("snake_body")
                if body_image and self.asset_manager.use_images:
                    surface.blit(body_image, rect.topleft)
                else:
                    # Рисуем увеличенное тело змейки
                    pygame.draw.rect(surface, SNAKE_BODY_COLOR, rect)
                    pygame.draw.rect(surface, (SNAKE_BODY_COLOR[0]-10, SNAKE_BODY_COLOR[1]-10, SNAKE_BODY_COLOR[2]-10), rect, 3)
    
    def draw_eyes(self, surface, rect):
        eye_size = GRID_SIZE // 5
        
        if self.direction == RIGHT:
            eye_pos = (rect.right - eye_size - 2, rect.top + eye_size)
        elif self.direction == LEFT:
            eye_pos = (rect.left + 2, rect.top + eye_size)
        elif self.direction == UP:
            eye_pos = (rect.left + eye_size, rect.top + 2)
        else:
            eye_pos = (rect.left + eye_size, rect.bottom - eye_size - 2)
        
        pygame.draw.rect(surface, (255, 255, 255), 
                        (eye_pos[0], eye_pos[1], eye_size, eye_size))
        
        if self.direction == RIGHT:
            eye_pos = (rect.right - eye_size - 2, rect.bottom - eye_size * 2)
        elif self.direction == LEFT:
            eye_pos = (rect.left + 2, rect.bottom - eye_size * 2)
        elif self.direction == UP:
            eye_pos = (rect.right - eye_size * 2, rect.top + 2)
        else:
            eye_pos = (rect.right - eye_size * 2, rect.bottom - eye_size - 2)
        
        pygame.draw.rect(surface, (255, 255, 255), 
                        (eye_pos[0], eye_pos[1], eye_size, eye_size))

class Food:
    def __init__(self, asset_manager):
        self.asset_manager = asset_manager
        self.position = (0, 0)
        self.randomize_position()
        
    def randomize_position(self):
        self.position = (random.randint(0, GRID_WIDTH - 1), 
                         random.randint(0, GRID_HEIGHT - 1))
    
    def draw(self, surface):
        rect = pygame.Rect(self.position[0] * GRID_SIZE, 
                          self.position[1] * GRID_SIZE, 
                          GRID_SIZE, GRID_SIZE)
        
        food_image = self.asset_manager.get_image("food")
        if food_image and self.asset_manager.use_images:
            surface.blit(food_image, rect.topleft)
        else:
            # Рисуем увеличенную еду
            pygame.draw.rect(surface, FOOD_COLOR, rect)
            pygame.draw.rect(surface, (FOOD_COLOR[0]-20, FOOD_COLOR[1]-20, FOOD_COLOR[2]-20), rect, 4)
            
            # Увеличиваем стебель и лист
            stem_rect = pygame.Rect(rect.centerx - 4, rect.top - 10, 8, 12)
            pygame.draw.rect(surface, (139, 69, 19), stem_rect)
            leaf_rect = pygame.Rect(rect.centerx + 4, rect.top - 6, 12, 8)
            pygame.draw.ellipse(surface, (50, 168, 82), leaf_rect)

class Game:
    def __init__(self):
        # Создаем окно на весь экран
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("Happy African Zlist - Полный экран")
        
        # Кнопка закрытия игры
        self.close_button = CloseButton(SCREEN_WIDTH)
        
        # Увеличиваем шрифты для полного экрана
        self.clock = pygame.time.Clock()
        base_font_size = 25
        self.font = pygame.font.SysFont('Arial', int(base_font_size * SCALE_FACTOR * 0.8))
        self.big_font = pygame.font.SysFont('Arial', int(base_font_size * SCALE_FACTOR * 1.5), bold=True)
        
        # Менеджер звуков
        self.sound_manager = SoundManager()
        
        # Менеджер ресурсов
        self.asset_manager = AssetManager()
        assets_loaded = self.asset_manager.load_all_assets()
        
        if assets_loaded:
            print("🎉 Все изображения успешно загружены!")
            print(f"📺 Размер экрана: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
            print(f"📏 Размер клетки: {GRID_SIZE}x{GRID_SIZE}")
            print(f"🎮 Размер змейки увеличен в {SCALE_FACTOR} раза")
        else:
            print("🎨 Используются стандартные цвета")
        
        # Загружаем звуки
        self.load_sounds()
        
        # Загружаем музыку
        self.load_music("snake_assets/music.mp3")
        
        # Игровые объекты
        self.snake = Snake(self.asset_manager, self.sound_manager)
        self.food = Food(self.asset_manager)
        self.plane = Plane(self.asset_manager, self.sound_manager)
        
        # Списки опасностей
        self.mines = []
        self.meteors = [Meteor(self.asset_manager, self.sound_manager) for _ in range(3)]
        
        # Игровые переменные
        self.game_over = False
        self.speed = FPS
        self.show_instructions = True
        self.show_volume_controls = False
        self.difficulty_level = 1
        self.mine_spawn_timer = 0
        self.meteor_spawn_timer = 0
        self.respawn_timer = 0
    
    def load_music(self, music_path):
        """Загружает фоновую музыку"""
        if not os.path.exists("snake_assets"):
            os.makedirs("snake_assets")
        
        if not self.sound_manager.load_music(music_path):
            print("\n" + "="*60)
            print("🎵 КАК ДОБАВИТЬ МУЗЫКУ:")
            print("="*60)
            print("1. Поместите файл музыки в папку 'snake_assets'")
            print("2. Назовите его 'music.mp3'")
            print("3. ИЛИ измените путь в строке 687:")
            print("   self.load_music('snake_assets/ваша_музыка.mp3')")
            print("="*60 + "\n")
    
    def load_sounds(self):
        """Загружает звуковые эффекты"""
        if not os.path.exists("snake_assets/sounds"):
            os.makedirs("snake_assets/sounds", exist_ok=True)
            print("📁 Создана папка 'snake_assets/sounds' для звуков")
        
        sound_files = {
            "eat": "snake_assets/sounds/eat.wav",
            "game_over": "snake_assets/sounds/game_over.wav",
            "explosion": "snake_assets/sounds/explosion.wav",
            "bomb_drop": "snake_assets/sounds/bomb_drop.wav"
        }
        
        for name, path in sound_files.items():
            if not self.sound_manager.load_sound(name, path):
                print(f"⚠️ Звук '{name}' не загружен")
                print(f"   Создайте файл: {path}")

    def draw_grid(self):
        # Рисуем сетку с увеличенными размерами
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT), 2)
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y), 2)
    
    def draw_border(self):
        pygame.draw.rect(self.screen, BORDER_COLOR, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), 15)
    
    def draw_score(self):
        score_text = self.font.render(f'Очки: {self.snake.score}', True, TEXT_COLOR)
        length_text = self.font.render(f'Длина: {self.snake.length}', True, TEXT_COLOR)
        speed_text = self.font.render(f'Скорость: {self.speed}', True, TEXT_COLOR)
        difficulty_text = self.font.render(f'Уровень: {self.difficulty_level}', True, TEXT_COLOR)
        lives_text = self.font.render(f'Жизни: {self.snake.lives}', True, TEXT_COLOR)
        
        # Показываем неуязвимость
        if self.snake.invulnerable:
            inv_text = self.font.render('НЕУЯЗВИМ!', True, (255, 255, 0))
            self.screen.blit(inv_text, (SCREEN_WIDTH // 2 - 80, 70))
        
        music_status = "ВКЛ" if self.sound_manager.music_playing else "ВЫКЛ"
        music_text = self.font.render(f'Музыка: {music_status} (M)', True, TEXT_COLOR)
        
        mines_text = self.font.render(f'Мин: {len(self.mines)}', True, TEXT_COLOR)
        
        # Располагаем текст по краям экрана (ниже кнопки закрытия)
        self.screen.blit(score_text, (20, 90))
        self.screen.blit(length_text, (SCREEN_WIDTH - 200, 90))
        self.screen.blit(speed_text, (SCREEN_WIDTH // 2 - 100, 90))
        self.screen.blit(difficulty_text, (SCREEN_WIDTH // 2 - 100, 130))
        self.screen.blit(lives_text, (SCREEN_WIDTH - 200, 130))
        self.screen.blit(music_text, (20, SCREEN_HEIGHT - 50))
        self.screen.blit(mines_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 50))
    
    def draw_close_button(self):
        """Рисует кнопку закрытия игры"""
        self.close_button.draw(self.screen)
    
    def draw_instructions(self):
        """Рисует инструкции по управлению"""
        instructions = [
            "HAPPY AFRICAN ZLIST",
            "ПОЛНЫЙ ЭКРАН - ВСЕ УВЕЛИЧЕНО В 3 РАЗА!",
            "",
            "УПРАВЛЕНИЕ:",
            "Стрелки или WASD - движение",
            "ПРОБЕЛ - пауза",
            "R - новая игра",
            "M - вкл/выкл музыку",
            "V - настройки громкости",
            "ESC - выход из игры",
            "Кнопка ЗАКРЫТЬ - выход из игры",
            "",
            "ОПАСНОСТИ:",
            "• Самолет сбрасывает мины",
            "• Мины мигают перед взрывом",
            "• Метеориты падают с неба",
            "• Столкновение уменьшает змейку",
            "",
            "У ВАС ЕСТЬ 3 ЖИЗНИ!",
            "",
            f"Размер экрана: {SCREEN_WIDTH}x{SCREEN_HEIGHT}",
            f"Размер змейки: {GRID_SIZE}x{GRID_SIZE} пикселей"
        ]
        
        # Фон для инструкций
        pygame.draw.rect(self.screen, (0, 0, 0, 200), 
                        (SCREEN_WIDTH//2 - 400, 50, 800, SCREEN_HEIGHT - 100), 
                        border_radius=20)
        pygame.draw.rect(self.screen, (50, 168, 82), 
                        (SCREEN_WIDTH//2 - 400, 50, 800, SCREEN_HEIGHT - 100), 
                        5, border_radius=20)
        
        for i, text in enumerate(instructions):
            if i == 0:
                color = (255, 200, 50)
                font = pygame.font.SysFont('Arial', 60, bold=True)
            elif i == 1:
                color = (255, 100, 100)
                font = pygame.font.SysFont('Arial', 40, bold=True)
            elif i == 3 or i == 12:
                color = (50, 168, 82)
                font = pygame.font.SysFont('Arial', 36, bold=True)
            else:
                color = TEXT_COLOR
                font = self.font
            
            text_surface = font.render(text, True, color)
            x_pos = SCREEN_WIDTH // 2 - text_surface.get_width() // 2
            y_pos = 100 + i * 40
            self.screen.blit(text_surface, (x_pos, y_pos))
        
        # Кнопка "Начать игру"
        start_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT - 120, 300, 70)
        pygame.draw.rect(self.screen, (50, 168, 82), start_rect, border_radius=15)
        pygame.draw.rect(self.screen, TEXT_COLOR, start_rect, 4, border_radius=15)
        start_text = self.big_font.render("НАЧАТЬ ИГРУ", True, TEXT_COLOR)
        self.screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, SCREEN_HEIGHT - 105))
        
        return start_rect
    
    def draw_volume_controls(self):
        """Рисует панель управления громкостью"""
        # Фон
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        panel_width = 600
        panel_height = 500
        
        pygame.draw.rect(self.screen, (0, 0, 0, 220), 
                        (center_x - panel_width//2, center_y - panel_height//2, 
                         panel_width, panel_height), border_radius=20)
        pygame.draw.rect(self.screen, (50, 168, 82), 
                        (center_x - panel_width//2, center_y - panel_height//2, 
                         panel_width, panel_height), 5, border_radius=20)
        
        title = self.big_font.render("НАСТРОЙКИ ГРОМКОСТИ", True, TEXT_COLOR)
        self.screen.blit(title, (center_x - title.get_width() // 2, center_y - 220))
        
        music_vol = self.sound_manager.music_volume
        bar_width = 400
        bar_x = center_x - bar_width // 2
        
        # Полоса громкости музыки
        pygame.draw.rect(self.screen, (100, 100, 100), 
                        (bar_x, center_y - 120, bar_width, 40), border_radius=10)
        pygame.draw.rect(self.screen, (50, 168, 82), 
                        (bar_x, center_y - 120, int(bar_width * music_vol), 40), border_radius=10)
        music_text = self.font.render(f"Музыка: {int(music_vol * 100)}%", True, TEXT_COLOR)
        self.screen.blit(music_text, (bar_x, center_y - 170))
        
        sound_vol = self.sound_manager.sound_volume
        # Полоса громкости звуков
        pygame.draw.rect(self.screen, (100, 100, 100), 
                        (bar_x, center_y - 20, bar_width, 40), border_radius=10)
        pygame.draw.rect(self.screen, (50, 168, 82), 
                        (bar_x, center_y - 20, int(bar_width * sound_vol), 40), border_radius=10)
        sound_text = self.font.render(f"Звуки: {int(sound_vol * 100)}%", True, TEXT_COLOR)
        self.screen.blit(sound_text, (bar_x, center_y - 70))
        
        keys = [
            "СТРЕЛКА ВВЕРХ/ВНИЗ - регулировка музыки",
            "СТРЕЛКА ВЛЕВО/ВПРАВО - регулировка звуков",
            "ENTER - применить и выйти",
            "ESC - отмена"
        ]
        
        for i, text in enumerate(keys):
            text_surface = self.font.render(text, True, TEXT_COLOR)
            self.screen.blit(text_surface, 
                           (center_x - text_surface.get_width() // 2, 
                            center_y + 40 + i * 50))
    
    def draw_death_screen(self):
        """Рисует экран смерти с перезапуском"""
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        if self.respawn_timer > 0:
            # Показываем обратный отсчет
            countdown = self.font.render(f"Перезапуск через: {self.respawn_timer//10}", True, TEXT_COLOR)
            self.screen.blit(countdown, 
                           (center_x - countdown.get_width() // 2, 
                            center_y + 100))
        else:
            # Показываем обычный экран смерти
            death_surface = self.big_font.render('ВЫ ПОТЕРЯЛИ ЖИЗНЬ!', True, (220, 60, 60))
            lives_surface = self.font.render(f'Осталось жизней: {self.snake.lives}', True, TEXT_COLOR)
            continue_surface = self.font.render('Игра перезапустится автоматически...', True, TEXT_COLOR)
            
            self.screen.blit(death_surface, 
                            (center_x - death_surface.get_width() // 2, 
                             center_y - 100))
            self.screen.blit(lives_surface, 
                            (center_x - lives_surface.get_width() // 2, 
                             center_y))
            self.screen.blit(continue_surface, 
                            (center_x - continue_surface.get_width() // 2, 
                             center_y + 60))
    
    def draw_game_over(self):
        """Рисует окончательный экран проигрыша"""
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        game_over_surface = self.big_font.render('ИГРА ОКОНЧЕНА!', True, (220, 60, 60))
        score_surface = self.font.render(f'Ваш счет: {self.snake.score}', True, TEXT_COLOR)
        restart_surface = self.font.render('Нажмите R для новой игры', True, TEXT_COLOR)
        
        self.screen.blit(game_over_surface, 
                        (center_x - game_over_surface.get_width() // 2, 
                         center_y - 100))
        self.screen.blit(score_surface, 
                        (center_x - score_surface.get_width() // 2, 
                         center_y))
        self.screen.blit(restart_surface, 
                        (center_x - restart_surface.get_width() // 2, 
                         center_y + 60))
    
    def update_difficulty(self):
        """Обновляет уровень сложности в зависимости от счета"""
        if self.snake.score >= 100:
            self.difficulty_level = 4
        elif self.snake.score >= 70:
            self.difficulty_level = 3
        elif self.snake.score >= 40:
            self.difficulty_level = 2
        else:
            self.difficulty_level = 1
        
        self.speed = FPS + self.difficulty_level
        self.plane.bomb_interval = max(30, 90 - self.difficulty_level * 15)
    
    def spawn_mine(self):
        """Создает новую мину"""
        mine_x = random.randint(GRID_SIZE, SCREEN_WIDTH - GRID_SIZE)
        mine_y = random.randint(SCREEN_HEIGHT // 2, SCREEN_HEIGHT - GRID_SIZE)
        self.mines.append(Mine(mine_x, mine_y, self.asset_manager))
    
    def spawn_meteor(self):
        """Создает новый метеорит"""
        self.meteors.append(Meteor(self.asset_manager, self.sound_manager))
    
    def handle_keys(self):
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        # Обновляем состояние кнопки закрытия
        self.close_button.update(mouse_pos)
        
        # Проверяем нажатие на кнопку закрытия
        if self.close_button.is_clicked(mouse_pos, mouse_pressed):
            pygame.quit()
            sys.exit()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.show_volume_controls:
                        self.show_volume_controls = False
                    else:
                        pygame.quit()
                        sys.exit()
                
                if event.key == pygame.K_v:
                    self.show_volume_controls = not self.show_volume_controls
                
                if self.show_volume_controls:
                    if event.key == pygame.K_RETURN:
                        self.show_volume_controls = False
                    elif event.key == pygame.K_UP:
                        self.sound_manager.set_music_volume(self.sound_manager.music_volume + 0.1)
                    elif event.key == pygame.K_DOWN:
                        self.sound_manager.set_music_volume(self.sound_manager.music_volume - 0.1)
                    elif event.key == pygame.K_RIGHT:
                        self.sound_manager.set_sound_volume(self.sound_manager.sound_volume + 0.1)
                    elif event.key == pygame.K_LEFT:
                        self.sound_manager.set_sound_volume(self.sound_manager.sound_volume - 0.1)
                    continue
                
                if event.key == pygame.K_m:
                    self.sound_manager.toggle_music()
                
                if self.show_instructions:
                    if event.key == pygame.K_RETURN:
                        self.show_instructions = False
                    continue
                
                # Всегда можно перезапустить игру
                if event.key == pygame.K_r:
                    self.restart_game()
                
                if event.key == pygame.K_SPACE and not self.game_over and self.respawn_timer == 0:
                    paused = True
                    while paused:
                        for e in pygame.event.get():
                            if e.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            if e.type == pygame.KEYDOWN:
                                if e.key == pygame.K_SPACE:
                                    paused = False
                                if e.key == pygame.K_ESCAPE:
                                    pygame.quit()
                                    sys.exit()
                        
                        pause_surface = self.big_font.render('ПАУЗА', True, TEXT_COLOR)
                        continue_surface = self.font.render('Нажмите ПРОБЕЛ для продолжения', True, TEXT_COLOR)
                        
                        self.screen.blit(pause_surface, 
                                       (SCREEN_WIDTH // 2 - pause_surface.get_width() // 2, 
                                        SCREEN_HEIGHT // 2 - 50))
                        self.screen.blit(continue_surface, 
                                       (SCREEN_WIDTH // 2 - continue_surface.get_width() // 2, 
                                        SCREEN_HEIGHT // 2 + 20))
                        
                        pygame.display.update()
                        self.clock.tick(5)
                
                # Управление змейкой только когда игра активна
                if not self.game_over and not self.show_instructions and self.respawn_timer == 0:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.snake.turn(UP)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.snake.turn(DOWN)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.snake.turn(LEFT)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.snake.turn(RIGHT)
        
        if self.show_instructions and pygame.mouse.get_pressed()[0]:
            mouse_pos = pygame.mouse.get_pos()
            start_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT - 120, 300, 70)
            if start_rect.collidepoint(mouse_pos):
                self.show_instructions = False
    
    def restart_game(self):
        """Полностью перезапускает игру"""
        self.snake.reset()
        self.food.randomize_position()
        self.plane.reset()
        self.mines.clear()
        self.meteors = [Meteor(self.asset_manager, self.sound_manager) for _ in range(3)]
        self.game_over = False
        self.speed = FPS
        self.difficulty_level = 1
        self.mine_spawn_timer = 0
        self.meteor_spawn_timer = 0
        self.respawn_timer = 0
        if "eat" in self.sound_manager.sounds:
            self.sound_manager.play_sound("eat")
    
    def respawn_snake(self):
        """Перезапускает змейку после смерти"""
        self.snake.reset()
        self.snake.score = max(0, self.snake.score - 20)
        self.food.randomize_position()
        self.mines.clear()
        self.meteors = [Meteor(self.asset_manager, self.sound_manager) for _ in range(3)]
        self.respawn_timer = 0
    
    def run(self):
        while True:
            self.handle_keys()
            
            if self.show_instructions:
                background = self.asset_manager.get_image("background")
                if background:
                    self.screen.blit(background, (0, 0))
                else:
                    self.screen.fill(BACKGROUND)
                
                self.draw_instructions()
                pygame.display.update()
                self.clock.tick(FPS)
                continue
            
            if self.show_volume_controls:
                background = self.asset_manager.get_image("background")
                if background:
                    self.screen.blit(background, (0, 0))
                else:
                    self.screen.fill(BACKGROUND)
                
                self.draw_volume_controls()
                pygame.display.update()
                self.clock.tick(FPS)
                continue
            
            # Обработка перезапуска после смерти
            if self.respawn_timer > 0:
                self.respawn_timer -= 1
                if self.respawn_timer == 0:
                    self.respawn_snake()
            
            if not self.game_over and self.respawn_timer == 0:
                # Движение змейки
                if not self.snake.move():
                    # Змейка умерла от столкновения с собой
                    if self.snake.lives > 0:
                        # Есть еще жизни - показываем экран смерти с таймером
                        self.respawn_timer = 50
                    else:
                        # Жизни закончились - игра окончена
                        self.game_over = True
                
                # Проверка на съедание еды
                if self.snake.get_head_position() == self.food.position:
                    self.snake.grow()
                    self.food.randomize_position()
                    
                    while self.food.position in self.snake.positions:
                        self.food.randomize_position()
                    
                    self.update_difficulty()
                
                # Обновляем самолет
                self.plane.update(self.mines)
                
                # Обновляем мины и проверяем столкновения
                for mine in self.mines[:]:
                    if not mine.update():
                        self.mines.remove(mine)
                    elif mine.check_collision(self.snake.get_head_position()):
                        mine.explode()
                        if self.snake.take_damage():
                            if self.snake.lives <= 0:
                                self.game_over = True
                            elif self.snake.lives > 0:
                                self.respawn_timer = 50
                
                # Обновляем метеориты и проверяем столкновения
                for meteor in self.meteors[:]:
                    if not meteor.update():
                        self.meteors.remove(meteor)
                        if random.random() < 0.3:
                            self.spawn_meteor()
                    elif meteor.check_collision(self.snake.get_head_position()):
                        if self.snake.take_damage():
                            if self.snake.lives <= 0:
                                self.game_over = True
                            elif self.snake.lives > 0:
                                self.respawn_timer = 50
                
                # Спавн новых мин
                self.mine_spawn_timer += 1
                if self.mine_spawn_timer >= 120 - self.difficulty_level * 20:
                    if len(self.mines) < 8 + self.difficulty_level * 2:
                        self.spawn_mine()
                    self.mine_spawn_timer = 0
                
                # Спавн новых метеоритов
                self.meteor_spawn_timer += 1
                if self.meteor_spawn_timer >= 180 - self.difficulty_level * 30:
                    if len(self.meteors) < 3 + self.difficulty_level:
                        self.spawn_meteor()
                    self.meteor_spawn_timer = 0
            
            # Отрисовка
            background = self.asset_manager.get_image("background")
            if background:
                self.screen.blit(background, (0, 0))
            else:
                self.screen.fill(BACKGROUND)
            
            self.draw_grid()
            self.draw_border()
            
            # Рисуем мины
            for mine in self.mines:
                mine.draw(self.screen)
            
            # Рисуем метеориты
            for meteor in self.meteors:
                meteor.draw(self.screen)
            
            # Рисуем змейку и еду
            self.snake.draw(self.screen)
            self.food.draw(self.screen)
            
            # Рисуем самолет
            self.plane.draw(self.screen)
            
            self.draw_score()
            
            # Рисуем кнопку закрытия (поверх всего)
            if not self.show_instructions and not self.show_volume_controls:
                self.draw_close_button()
            
            # Показываем соответствующий экран
            if self.respawn_timer > 0:
                self.draw_death_screen()
            elif self.game_over:
                self.draw_game_over()
            
            pygame.display.update()
            self.clock.tick(self.speed)

if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎮 ДОБРО ПОЖАЛОВАТЬ В HAPPY AFRICAN ZLIST!")
    print("="*80)
    print(f"📺 ИГРА ЗАПУЩЕНА В РЕЖИМЕ ПОЛНОГО ЭКРАНА")
    print(f"🖥️  Размер экрана: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
    print(f"📏 Размер всех объектов увеличен в 3 раза")
    print(f"🐍 Размер змейки: {GRID_SIZE}x{GRID_SIZE} пикселей")
    print("="*80)
    print("Управление:")
    print("  • ESC - выход из игры")
    print("  • Кнопка 'ЗАКРЫТЬ' в правом верхнем углу - выход из игры")
    print("  • R - перезапуск игры")
    print("="*80 + "\n")
    
    game = Game()
    game.run()