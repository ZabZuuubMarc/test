import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1280, 720
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NOVA // Arena")
clock = pygame.time.Clock()

# Farben
BG = (8, 10, 18)
GRID = (24, 31, 48)
CYAN = (75, 220, 255)
WHITE = (238, 244, 255)
RED = (255, 74, 92)
ORANGE = (255, 166, 74)
GREEN = (91, 230, 170)
PURPLE = (181, 112, 255)

font = pygame.font.SysFont("consolas", 18)
big_font = pygame.font.SysFont("consolas", 48, bold=True)


class Particle:
    def __init__(self, x, y, color, speed=180, size=3):
        angle = random.uniform(0, math.tau)
        velocity = random.uniform(speed * 0.35, speed)
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * velocity
        self.color = color
        self.size = random.randint(max(1, size - 1), size + 2)
        self.life = random.uniform(0.25, 0.65)

    def update(self, dt):
        self.life -= dt
        self.pos += self.vel * dt
        self.vel *= 0.94

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, self.pos, max(1, int(self.size * self.life)))


class Bullet:
    def __init__(self, x, y, direction):
        self.pos = pygame.Vector2(x, y)
        self.vel = direction * 720
        self.radius = 4
        self.life = 1.1

    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    def draw(self, surface):
        tail = self.pos - self.vel.normalize() * 14
        pygame.draw.line(surface, CYAN, tail, self.pos, 4)
        pygame.draw.circle(surface, WHITE, self.pos, self.radius)


class Enemy:
    def __init__(self, x, y, elite=False):
        self.pos = pygame.Vector2(x, y)
        self.elite = elite
        self.radius = 21 if elite else 14
        self.health = 110 if elite else 55
        self.max_health = self.health
        self.speed = 75 if elite else random.randint(105, 145)
        self.attack_timer = 0

    def update(self, dt, player):
        direction = player.pos - self.pos
        if direction.length_squared() > 1:
            direction.normalize_ip()
            self.pos += direction * self.speed * dt
        self.attack_timer -= dt

    def draw(self, surface):
        color = PURPLE if self.elite else RED
        pygame.draw.circle(surface, (20, 10, 28), self.pos, self.radius + 5)
        pygame.draw.circle(surface, color, self.pos, self.radius)
        pygame.draw.circle(surface, WHITE, self.pos, 4)

        width = self.radius * 2
        pygame.draw.rect(surface, (55, 15, 25), (self.pos.x - width // 2, self.pos.y - self.radius - 12, width, 5))
        pygame.draw.rect(surface, RED, (self.pos.x - width // 2, self.pos.y - self.radius - 12, width * self.health / self.max_health, 5))


class Player:
    def __init__(self):
        self.pos = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
        self.radius = 16
        self.speed = 280
        self.health = 100
        self.max_health = 100
        self.shield = 100
        self.max_shield = 100
        self.shield_delay = 0
        self.dash_cooldown = 0
        self.dash_timer = 0
        self.dash_direction = pygame.Vector2()
        self.shoot_cooldown = 0
        self.angle = 0

    def update(self, dt, enemies):
        keys = pygame.key.get_pressed()
        movement = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a], keys[pygame.K_s] - keys[pygame.K_w])
        if movement.length_squared() > 0:
            movement.normalize_ip()

        self.dash_cooldown = max(0, self.dash_cooldown - dt)
        self.shoot_cooldown = max(0, self.shoot_cooldown - dt)
        self.shield_delay = max(0, self.shield_delay - dt)

        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.pos += self.dash_direction * 950 * dt
        else:
            self.pos += movement * self.speed * dt

        mx, my = pygame.mouse.get_pos()
        mouse = pygame.Vector2(mx, my)
        aim = mouse - self.pos
        if aim.length_squared() > 0:
            aim.normalize_ip()
            self.angle = math.atan2(aim.y, aim.x)

        self.pos.x = max(self.radius, min(WIDTH - self.radius, self.pos.x))
        self.pos.y = max(self.radius, min(HEIGHT - self.radius, self.pos.y))

        if pygame.mouse.get_pressed()[0] and self.shoot_cooldown <= 0:
            bullets.append(Bullet(self.pos.x + aim.x * 22, self.pos.y + aim.y * 22, aim))
            self.shoot_cooldown = 0.12
            for _ in range(3):
                particles.append(Particle(self.pos.x + aim.x * 24, self.pos.y + aim.y * 24, CYAN, 70, 2))

        if self.shield_delay <= 0 and self.shield < self.max_shield:
            self.shield = min(self.max_shield, self.shield + 18 * dt)

        for enemy in enemies:
            delta = enemy.pos - self.pos
            if delta.length() < enemy.radius + self.radius:
                if self.shield > 0:
                    self.shield = max(0, self.shield - 22 * dt)
                    self.shield_delay = 2.0
                else:
                    self.health = max(0, self.health - 16 * dt)

    def dash(self):
        if self.dash_cooldown <= 0:
            keys = pygame.key.get_pressed()
            direction = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a], keys[pygame.K_s] - keys[pygame.K_w])
            if direction.length_squared() == 0:
                direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
            direction.normalize_ip()
            self.dash_direction = direction
            self.dash_timer = 0.16
            self.dash_cooldown = 1.0
            for _ in range(16):
                particles.append(Particle(self.pos.x, self.pos.y, CYAN, 260, 4))

    def draw(self, surface):
        pygame.draw.circle(surface, (12, 28, 43), self.pos, self.radius + 7)
        pygame.draw.circle(surface, CYAN, self.pos, self.radius)
        pygame.draw.circle(surface, WHITE, self.pos, 5)

        end = self.pos + pygame.Vector2(math.cos(self.angle), math.sin(self.angle)) * 29
        pygame.draw.line(surface, WHITE, self.pos, end, 6)

        if self.dash_cooldown > 0:
            dash_alpha = int(70 + 185 * (1 - self.dash_cooldown))
            pygame.draw.circle(surface, (*CYAN, dash_alpha), self.pos, self.radius + 10, 2)


def spawn_enemy(wave):
    side = random.choice(("top", "right", "bottom", "left"))
    if side == "top":
        pos = pygame.Vector2(random.randint(20, WIDTH - 20), -30)
    elif side == "right":
        pos = pygame.Vector2(WIDTH + 30, random.randint(20, HEIGHT - 20))
    elif side == "bottom":
        pos = pygame.Vector2(random.randint(20, WIDTH - 20), HEIGHT + 30)
    else:
        pos = pygame.Vector2(-30, random.randint(20, HEIGHT - 20))
    return Enemy(pos.x, pos.y, elite=(wave >= 3 and random.random() < 0.18))


def draw_background(surface):
    surface.fill(BG)
    for x in range(0, WIDTH, 64):
        pygame.draw.line(surface, GRID, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 64):
        pygame.draw.line(surface, GRID, (0, y), (WIDTH, y), 1)

    for rect in ((80, 80, 180, 16), (1020, 620, 180, 16), (1020, 80, 16, 180), (80, 620, 16, 180)):
        pygame.draw.rect(surface, (18, 41, 59), rect)
        pygame.draw.rect(surface, CYAN, rect, 1)


def draw_hud(surface, player, wave, kills):
    pygame.draw.rect(surface, (10, 15, 25), (25, 20, 330, 86))
    pygame.draw.rect(surface, CYAN, (25, 20, 330, 86), 1)

    pygame.draw.rect(surface, (52, 25, 40), (45, 45, 220, 12))
    pygame.draw.rect(surface, RED, (45, 45, 220 * player.health / player.max_health, 12))
    pygame.draw.rect(surface, (25, 45, 62), (45, 64, 220, 12))
    pygame.draw.rect(surface, CYAN, (45, 64, 220 * player.shield / player.max_shield, 12))

    surface.blit(font.render("HP", True, WHITE), (280, 39))
    surface.blit(font.render("SH", True, WHITE), (280, 58))

    wave_text = big_font.render(f"WAVE {wave}", True, WHITE)
    surface.blit(wave_text, (WIDTH - wave_text.get_width() - 25, 25))
    kill_text = font.render(f"KILLS  {kills}", True, CYAN)
    surface.blit(kill_text, (WIDTH - kill_text.get_width() - 25, 82))

    dash_text = font.render("SHIFT: DASH", True, WHITE if player.dash_cooldown <= 0 else (90, 100, 115))
    surface.blit(dash_text, (25, HEIGHT - 40))


player = Player()
bullets = []
enemies = []
particles = []
wave = 1
kills = 0
spawn_timer = 1.0
wave_timer = 18.0
running = True
game_over = False

while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_SPACE) and not game_over:
                player.dash()
            if event.key == pygame.K_r and game_over:
                player = Player()
                bullets = []
                enemies = []
                particles = []
                wave = 1
                kills = 0
                spawn_timer = 1.0
                wave_timer = 18.0
                game_over = False

    if not game_over:
        player.update(dt, enemies)

        spawn_timer -= dt
        if spawn_timer <= 0:
            enemies.append(spawn_enemy(wave))
            spawn_timer = max(0.28, 1.15 - wave * 0.09)

        wave_timer -= dt
        if wave_timer <= 0:
            wave += 1
            wave_timer = max(8.0, 18.0 - wave)

        for bullet in bullets:
            bullet.update(dt)

        for enemy in enemies:
            enemy.update(dt, player)

        for particle in particles:
            particle.update(dt)

        for bullet in bullets:
            if bullet.life <= 0:
                continue
            for enemy in enemies:
                if (bullet.pos - enemy.pos).length() < enemy.radius + bullet.radius:
                    enemy.health -= 35
                    bullet.life = 0
                    for _ in range(7):
                        particles.append(Particle(enemy.pos.x, enemy.pos.y, RED, 150, 3))
                    break

        for enemy in enemies:
            if enemy.health <= 0:
                kills += 1
                for _ in range(12 if enemy.elite else 7):
                    particles.append(Particle(enemy.pos.x, enemy.pos.y, PURPLE if enemy.elite else RED, 220, 4))

        bullets = [bullet for bullet in bullets if bullet.life > 0]
        enemies = [enemy for enemy in enemies if enemy.health > 0]
        particles = [particle for particle in particles if particle.life > 0]

        if player.health <= 0:
            game_over = True

    draw_background(screen)

    for particle in particles:
        particle.draw(screen)
    for bullet in bullets:
        bullet.draw(screen)
    for enemy in enemies:
        enemy.draw(screen)
    player.draw(screen)
    draw_hud(screen, player, wave, kills)

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((4, 6, 12, 190))
        screen.blit(overlay, (0, 0))
        title = big_font.render("SYSTEM FAILURE", True, RED)
        hint = font.render("R - NEUSTART", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 45))
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()

pygame.quit()
