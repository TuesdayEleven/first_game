import pygame
import random
from config import WIDTH, CAR_IMAGES


CAR_Y_DOWN = 596
CAR_Y_UP = 527
PLAYER_LEFT_LIMIT = 0
PLAYER_RIGHT_LIMIT = WIDTH
PLAYER_TOP_LIMIT = 468
PLAYER_BOTTOM_LIMIT = 536
TELEPORT_DISTANCE = 220  # px
TELEPORT_COOLDOWN = 3000 # ms
FLASH_PACE = 3


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.score = 0
        self.image = pygame.image.load("assets/flash.png").convert_alpha()
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.speed = FLASH_PACE
        self.teleport_distance = TELEPORT_DISTANCE
        self.teleport_cooldown = 0  # ms
        self.teleport_max_time = TELEPORT_COOLDOWN

    def clamp_position(self):
        if self.rect.x < PLAYER_LEFT_LIMIT:
            self.rect.x = PLAYER_LEFT_LIMIT
        if self.rect.x > PLAYER_RIGHT_LIMIT - self.rect.width:
            self.rect.x = PLAYER_RIGHT_LIMIT - self.rect.width
        if self.rect.y < PLAYER_TOP_LIMIT:
            self.rect.y = PLAYER_TOP_LIMIT
        if self.rect.y > PLAYER_BOTTOM_LIMIT:
            self.rect.y = PLAYER_BOTTOM_LIMIT

    def handle_input(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_LEFT]:
            dx -= self.speed
        if keys[pygame.K_RIGHT]:
            dx += self.speed
        if keys[pygame.K_UP]:
            dy -= self.speed
        if keys[pygame.K_DOWN]:
            dy += self.speed
        self.rect.x += dx
        self.rect.y += dy
        self.clamp_position()

    def teleport(self):
        if self.teleport_cooldown > 0 or self.score < 30:
            return False
        self.rect.x += self.teleport_distance
        if self.rect.x > WIDTH - self.rect.width:  # не вылететь вправо
            self.rect.x = WIDTH - self.rect.width
        self.teleport_cooldown = self.teleport_max_time
        return True

    def update(self):
        self.handle_input()
        if self.teleport_cooldown > 0:
            self.teleport_cooldown -= 16


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, lane):
        super().__init__()
        self.lane = lane
        img_path = random.choice(CAR_IMAGES)
        self.original_image = pygame.image.load(img_path).convert_alpha()
        y = CAR_Y_DOWN if lane == "bottom" else CAR_Y_UP
        if lane == "top":
            self.image = self.original_image
            self.speed_mult = 1.8
        else:
            self.image = pygame.transform.flip(self.original_image, True, False)
            self.speed_mult = 0.7
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.passed = False

    def update(self, bg_speed):
        self.rect.x -= int(bg_speed * self.speed_mult)
        if self.rect.right < 0:
            self.kill()
