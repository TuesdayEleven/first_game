import pygame
import random
import logging
import os
from config import *
from db import ScoreDB
from sprites import Player, Obstacle


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('flash_game.log', encoding="UTF-8"),  # в файл
        logging.StreamHandler()                 # И в консоль
    ]
)

pygame.init()
score_db = ScoreDB()
if not os.path.exists(MUSIC_FILE):
    logging.warning(f"Файл музыки отсутствует: {MUSIC_FILE}")
else:
    try:
        pygame.mixer.music.load(MUSIC_FILE)
        pygame.mixer.music.play(-1)
        logging.info(f"Музыка загружена {MUSIC_FILE}")
    except pygame.error as e:
        logging.warning(f"pygame ошибка: {e}")

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Flash")
clock = pygame.time.Clock()
font_big = pygame.font.Font(None, 72)
font_small = pygame.font.Font(None, 36)


def preload_background(path):
    img = pygame.image.load(path).convert()
    logging.info(f"Изображение {path} загружено")
    return pygame.transform.scale(img, (WIDTH, HEIGHT))


def draw_screen(background, title_text, lines):  # lines: список (text, y_offset) относительно центра
    screen.blit(background, (0, 0))
    title = font_big.render(title_text, True, (255, 255, 255))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
    for text, y in lines:
        surf = font_small.render(text, True, (255, 255, 0))
        screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y))


def draw_highscores():
    # в цикле отрисовки:
    screen.blit(score_bg, (0, 0))
    title = font_big.render("Leaderboard", True, (255, 255, 255))
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))

    if not highscores:
        txt = font_small.render("No scores yet", True, (255, 255, 0))
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 180))
    else:
        for i, (name, s) in enumerate(highscores, start=1):
            line = font_small.render(f"{i}. {name}: {s}", True, (255, 255, 0))
            screen.blit(line, (WIDTH//2 - line.get_width()//2, 160 + i*35))

    back = font_small.render("Press ESC to back", True, (255, 255, 255))
    screen.blit(back, (WIDTH//2 - back.get_width()//2, HEIGHT - 30))


def draw_menu():
    lines = [
        ("[ENTER] Start", 180),
        ("[L] Leaderboard", 220),
        ("[C] Controls", 260),
        ("[ESC] Quit", 300)
    ]
    draw_screen(menu_bg, "The Flash: Central City Chase", lines)


def draw_enter_name():
    name_text = entering_name or "_"
    lines = [("Type your name and press ENTER", 220), (name_text, 280)]
    draw_screen(name_bg, "The Flash: Central City Chase", lines)


def draw_controls():
    screen.blit(controls_bg, (0, 0))


def draw_game_over():
    screen.blit(bg_city, (bg_x1, 0))
    screen.blit(bg_city, (bg_x2, 0))
    all_sprites.draw(screen)
    obstacles.draw(screen)
    go_text = font_big.render("GAME OVER", True, (255, 0, 0))
    info_text = font_small.render("Press ENTER to restart or ESC for menu", True, (0, 0, 0))
    screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, HEIGHT // 2 - 80))
    screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, HEIGHT // 2 - 20))


def draw_victory():
    screen.blit(victory_bg, (0, 0))


def restart_game():
    global player, all_sprites, obstacles, top_obstacles, bottom_obstacles, spawn_timer, game_start_time, current_stage
    spawn_timer = 0
    current_stage = 0
    game_start_time = pygame.time.get_ticks()
    obstacles.empty()
    top_obstacles.empty()
    bottom_obstacles.empty()
    all_sprites.empty()
    player = Player(100, GROUND_Y)
    all_sprites.add(player)


bg_city = preload_background("assets/city_bg.png")
score_bg = preload_background("assets/score_bg.png")
menu_bg = preload_background("assets/menu_bg.png")
name_bg = preload_background("assets/name_bg.png")
victory_bg = preload_background("assets/victory.png")
controls_bg = preload_background("assets/controls.png")

bg_x1 = 0
bg_x2 = WIDTH
bg_speed = 2

score_icon = pygame.image.load("assets/score_icon.png").convert_alpha()
score_icon_rect = score_icon.get_rect(topleft=(10, 10))
teleport = pygame.image.load("assets/teleport.png").convert_alpha()
teleport_icon_rect = teleport.get_rect(topleft=(200, 10))
font = pygame.font.Font(None, 32)  # стандартный шрифт

player = Player(100, GROUND_Y)
all_sprites = pygame.sprite.Group(player)
obstacles = pygame.sprite.Group()
top_obstacles = pygame.sprite.Group()
bottom_obstacles = pygame.sprite.Group()
#highscores = []
player_name = ""
entering_name = ""
state = "enter_name"
running = True

while running:
    dt = clock.tick(FPS)
    # -----------------------------------------------ШАГ 1: Events (ввод)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif state == "enter_name" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                player_name = entering_name.strip() or "Barry Allen"
                state = "menu"
            elif event.key == pygame.K_BACKSPACE:
                entering_name = entering_name[:-1]
            elif len(entering_name) < 15:
                entering_name += event.unicode
        elif state == "menu" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                restart_game()
                state = "game"
            elif event.key == pygame.K_l:
                highscores = score_db.fetch_highscores(limit=5)  # подгрузить
                state = "highscores"
            elif event.key == pygame.K_c:
                state = "controls"
            elif event.key == pygame.K_ESCAPE:
                running = False
        elif state == "highscores":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                state = "menu"
        elif state == "controls":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                state = "menu"
        elif state == "game":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state = "menu"
                elif event.key == pygame.K_SPACE:
                    if player.teleport():
                        player.score -= 30
        elif state == "game_over":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:  # снова играть
                    restart_game()
                    state = "game"
                elif event.key == pygame.K_ESCAPE:  # в меню
                    state = "menu"
        elif state == "victory":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state = "menu"

    # -----------------------------------------------ШАГ 2: Update (логика)
    STATE_HANDLERS = {
        "menu": draw_menu,
        "enter_name": draw_enter_name,
        "highscores": draw_highscores,
        "controls": draw_controls,
        "game_over": draw_game_over,
        "victory": draw_victory
    }
    if state in STATE_HANDLERS:
        STATE_HANDLERS[state]()
    elif state == "game":
        game_time_ms = pygame.time.get_ticks() - game_start_time
        if game_time_ms >= GAME_DURATION:
            player.score += 1000
            score_db.save_score(player_name, player.score)
            state = "victory"
            logging.info(f"ПОБЕДА! {player_name}: {player.score} очков")
            continue
        stage = min(int(game_time_ms / STAGE_DURATION), 3)
        if stage != current_stage:
            current_stage = stage
        # Динамика
        bg_speed = SPEED_BASE + stage * SPEED_INCREASE
        SPAWN_DELAY = max(MIN_SPAWN_DELAY, SPAWN_DELAY - stage * 200)
        # Спавн
        spawn_timer += dt
        if (spawn_timer >= SPAWN_DELAY and
                len(obstacles) < MAX_OBSTACLES and
                len(top_obstacles) < MAX_PER_LANE and
                len(bottom_obstacles) < MAX_PER_LANE):
            spawn_timer = 0
            lane = random.choice(["bottom", "top"])
            new_car = Obstacle(WIDTH + 50, lane)
            lane_group = bottom_obstacles if lane == "bottom" else top_obstacles
            too_close = any(
                abs(car.rect.centerx - new_car.rect.centerx) < MIN_DIST_X
                for car in lane_group)
            if not too_close:
                obstacles.add(new_car)
                lane_group.add(new_car)

        bg_x1 -= bg_speed * (dt / 16.67)
        bg_x2 -= bg_speed * (dt / 16.67)
        if bg_x1 <= -WIDTH: bg_x1 = WIDTH
        if bg_x2 <= -WIDTH: bg_x2 = WIDTH

        player.update()  # Если в Player есть update
        all_sprites.update()  # Общее обновление
        obstacles.update(bg_speed)  # Движение машин (из sprites.py)

        # Набор очков
        for obs in obstacles:
            if not obs.passed and obs.rect.right < player.rect.left:
                obs.passed = True
                player.score += 100

        # Коллизия
        hits = pygame.sprite.spritecollide(player, obstacles, False)
        if hits:
            score_db.save_score(player_name, player.score)
            state = "game_over"

        # -----------------------------------------------ШАГ 3: Render (отрисовка)
        screen.blit(bg_city, (bg_x1, 0))
        screen.blit(bg_city, (bg_x2, 0))
        obstacles.draw(screen)
        all_sprites.draw(screen)
        screen.blit(score_icon, score_icon_rect)
        score_text = font.render(f"Score: {player.score}", True, (0, 0, 0))
        screen.blit(score_text, (score_icon_rect.right + 5, score_icon_rect.top + 15))
        player_name_text = font.render(player_name, True, (0, 0, 0))
        screen.blit(player_name_text, (WIDTH - 150, 25))
        if player.teleport_cooldown <= 0 and player.score >= 30:
            screen.blit(teleport, teleport_icon_rect)

    pygame.display.flip()
