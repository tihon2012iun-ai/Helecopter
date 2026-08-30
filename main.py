import pygame 
import sys
import random
import asyncio
import os
import json

# Resource path for PyInstaller
def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# Initialization
pygame.init()
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Hileckopter")

# Colors
SKY_BLUE = (135, 206, 250)

# Application icon
icon_image = pygame.image.load(resource_path("Images/Icon.ico")).convert_alpha()
pygame.display.set_icon(icon_image)

# Loading resources
cloud_image = pygame.image.load(resource_path("Images/Cloud.png")).convert_alpha() 
coin_icon = pygame.transform.scale(pygame.image.load(resource_path("Images/Coin.png")), (60, 60)).convert_alpha()
helicopter_img = pygame.transform.scale(pygame.image.load(resource_path("Images/Helicopter.png")), (100, 100)).convert_alpha()
explosion_img = pygame.transform.scale(pygame.image.load(resource_path("Images/Explosion.png")), (100, 100)).convert_alpha()
bird1_img = pygame.transform.scale(pygame.image.load(resource_path("Images/Bird1.png")), (80, 80)).convert_alpha()
heart_img = pygame.transform.scale(pygame.image.load(resource_path("Images/Heart.png")) , (40, 40)).convert_alpha()

# Music
pygame.mixer.init()
coin_collect_sound = pygame.mixer.Sound(resource_path("Music/Sound_coins.ogg"))
music_menu = pygame.mixer.Sound(resource_path("Music/Music_menu.ogg"))
explosion_sound = pygame.mixer.Sound(resource_path("Music/Explosion.ogg"))
click = pygame.mixer.Sound(resource_path("Music/Click.ogg"))
music_game = pygame.mixer.Sound(resource_path("Music/Music_game.ogg"))

sound_volume = 0.5
music_volume = 0.5

def apply_volumes():
    coin_collect_sound.set_volume(sound_volume)
    explosion_sound.set_volume(sound_volume)
    click.set_volume(sound_volume)
    music_menu.set_volume(music_volume)
    music_game.set_volume(music_volume)

apply_volumes()

# Font
font = pygame.font.SysFont("Courier New", 30)

# Cloud
cloud_width = cloud_image.get_width()
cloud_x1 = 0
cloud_x2 = cloud_width
cloud_y = random.randint(50, 450) 
cloud_speed = 1 

# Button positions
play_pos = (WIDTH // 2, HEIGHT // 4)
settings_pos = (WIDTH // 2, HEIGHT // 4 + 150)
exit_pos = (WIDTH // 2, HEIGHT // 4 + 300)
back_pos = (WIDTH // 2, HEIGHT - 150)

# Game states
screen_state = "menu"
coins_collected = 0  
best_score = 0
helicopter_x = 100
helicopter_y = HEIGHT // 2
helicopter_speed = 6

# Birds
birds = []
bird_speed = 6

# Coins in the sky
coins = []
coin_speed = 4

# Hp
hp = 3

# Explosion
exploding = False
explosion_timer = 0

# Button covers
play_rect = pygame.Rect(0, 0, 0, 0)
settings_rect = pygame.Rect(0, 0, 0, 0)
exit_rect = pygame.Rect(0, 0, 0, 0)
back_button_rect = pygame.Rect(0, 0, 0, 0)

# Volume button covers
sound_up_rect = pygame.Rect(0, 0, 0, 0)
sound_down_rect = pygame.Rect(0, 0, 0, 0)
music_up_rect = pygame.Rect(0, 0, 0, 0)
music_down_rect = pygame.Rect(0, 0, 0, 0)

# Language buttons
lang_en_rect = pygame.Rect(0, 0, 0, 0)
lang_ru_rect = pygame.Rect(0, 0, 0, 0)

# Language system
LANGUAGES = {
    "English": {
        "record": "Record: {score}",
        "play": "Play",
        "settings": "Settings",
        "exit": "Exit",
        "back": "Back",
        "sound": "Sound: {percent}%",
        "music": "Music: {percent}%",
        "coins": "Coins: {count}",
        "select_language": "Select Language",
    },
    "Русский": {
        "record": "Рекорд: {score}",
        "play": "Играть",
        "settings": "Настройки",
        "exit": "Выход",
        "back": "Назад",
        "sound": "Звук: {percent}%",
        "music": "Музыка: {percent}%",
        "coins": "Монеты: {count}",
        "select_language": "Выберите язык",
    },
}

current_language = "English"

config_path = os.path.join(os.path.abspath("."), "config.json")
if os.path.exists(config_path):
    with open(config_path, "r") as f:
        saved = json.load(f)
        if saved.get("language") in LANGUAGES:
            current_language = saved["language"]
        best_score = saved.get("best_score", 0)

need_lang_select = current_language is None or not os.path.exists(config_path)

if need_lang_select:
    screen_state = "lang_select"

def tr(key, **kwargs):
    template = LANGUAGES[current_language][key]
    return template.format(**kwargs)

def save_config():
    with open(config_path, "w") as f:
        json.dump({"language": current_language, "best_score": best_score}, f)

# Volume button positions (label on left, buttons to the right — не перекрывают текст)
sound_label_x = WIDTH // 2 - 250
sound_label_y = HEIGHT // 3
sound_btn_left_x = WIDTH // 2 + 100
sound_btn_right_x = WIDTH // 2 + 230
sound_btn_y = sound_label_y + 30

music_label_x = WIDTH // 2 - 250
music_label_y = HEIGHT // 3 + 120
music_btn_left_x = WIDTH // 2 + 100
music_btn_right_x = WIDTH // 2 + 230
music_btn_y = music_label_y + 30

# Button
def draw_button(pos, text):

    text_surf = font.render(text, True, (0, 0, 0))
    w, h = text_surf.get_width() + 40, text_surf.get_height() + 20
    rect = pygame.Rect(pos[0] - w // 2, pos[1] - h // 2, w, h)

    mouse_pos = pygame.mouse.get_pos()
    if rect.collidepoint(mouse_pos):
        color = (200, 200, 200)
    else:
        color = (180, 180, 180)

    pygame.draw.rect(screen, color, rect, border_radius=15)
    screen.blit(text_surf, (rect.x + 20, rect.y + 10))
    return rect

# Background
def update_clouds():
    global cloud_x1, cloud_x2
    cloud_x1 -= cloud_speed
    cloud_x2 -= cloud_speed
    if cloud_x1 <= -cloud_width:
        cloud_x1 = cloud_x2 + cloud_width
    if cloud_x2 <= -cloud_width:
        cloud_x2 = cloud_x1 + cloud_width

def draw_background():
    screen.fill(SKY_BLUE)
    screen.blit(cloud_image, (cloud_x1, 30))
    screen.blit(cloud_image, (cloud_x2, cloud_y))

# Reset the game
def reset_game(): 
    global helicopter_y, birds, coins, exploding, hp, coins_collected
    hp = 3
    coins_collected = 0
    helicopter_y = HEIGHT // 2
    birds = []
    coins = []
    exploding = False

# Menu music
music_menu.play(-1)

# Main loop
async def main():
    global screen_state
    global coins_collected
    global best_score
    global helicopter_y
    global birds
    global coins
    global hp
    global exploding
    global explosion_timer
    global play_rect
    global settings_rect
    global exit_rect
    global back_button_rect
    global sound_up_rect
    global sound_down_rect
    global music_up_rect
    global music_down_rect
    global sound_volume
    global music_volume
    global current_language
    global need_lang_select
    global lang_en_rect
    global lang_ru_rect

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if need_lang_select and screen_state == "lang_select":
                    if lang_en_rect.collidepoint(mouse_pos):
                        click.play()
                        current_language = "English"
                        save_config()
                        need_lang_select = False
                        screen_state = "menu"
                    elif lang_ru_rect.collidepoint(mouse_pos):
                        click.play()
                        current_language = "Русский"
                        save_config()
                        need_lang_select = False
                        screen_state = "menu"
                elif screen_state == "menu":
                    if play_rect.collidepoint(mouse_pos):
                        click.play()
                        screen_state = "game"
                        music_menu.stop()
                        music_game.play(-1)
                    elif settings_rect.collidepoint(mouse_pos):
                        click.play()
                        screen_state = "settings"
                    elif exit_rect.collidepoint(mouse_pos):
                        click.play()
                        pygame.time.delay(120)
                        pygame.quit()
                elif screen_state == "settings":
                    if back_button_rect.collidepoint(mouse_pos):
                        click.play()
                        screen_state = "menu"
                    elif sound_up_rect.collidepoint(mouse_pos):
                        click.play()
                        sound_volume = min(1.0, sound_volume + 0.05)
                        apply_volumes()
                    elif sound_down_rect.collidepoint(mouse_pos):
                        click.play()
                        sound_volume = max(0.0, sound_volume - 0.05)
                        apply_volumes()
                    elif music_up_rect.collidepoint(mouse_pos):
                        click.play()
                        music_volume = min(1.0, music_volume + 0.05)
                        apply_volumes()
                    elif music_down_rect.collidepoint(mouse_pos):
                        click.play()
                        music_volume = max(0.0, music_volume - 0.05)
                        apply_volumes()
                elif screen_state == "game":
                    if back_button_rect.collidepoint(mouse_pos):
                        click.play()
                        if coins_collected > best_score:
                            best_score = coins_collected
                            save_config()
                        reset_game()
                        screen_state = "menu"
                        music_menu.play(-1)
                        music_game.stop()

        # Helicopter control
        if screen_state == "game" and not exploding:
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                helicopter_y -= helicopter_speed
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                helicopter_y += helicopter_speed
            helicopter_y = max(0, min(HEIGHT - 100, helicopter_y))

        # Drawing
        draw_background()
        update_clouds()

        # Language selection
        if need_lang_select and screen_state == "lang_select":
            sel_text = font.render(tr("select_language"), True, (0, 0, 0))
            screen.blit(sel_text, (WIDTH // 2 - sel_text.get_width() // 2, HEIGHT // 3 - 60))
            lang_en_rect = draw_button((WIDTH // 2 - 150, HEIGHT // 3 + 40), "English")
            lang_ru_rect = draw_button((WIDTH // 2 + 150, HEIGHT // 3 + 40), "Русский")

        # Menu
        elif screen_state == "menu":
            record_text = font.render(tr("record", score=best_score), True, (0, 0, 0))
            screen.blit(record_text, (20, 20))
            play_rect = draw_button(play_pos, tr("play"))
            settings_rect = draw_button(settings_pos, tr("settings"))
            exit_rect = draw_button(exit_pos, tr("exit"))

        # Settings screen
        elif screen_state == "settings":
            set_text = font.render(tr("settings"), True, (0, 0, 0))
            screen.blit(set_text, (WIDTH // 2 - set_text.get_width() // 2, HEIGHT // 3 - 100))

            sound_label = font.render(tr("sound", percent=int(sound_volume * 100)), True, (0, 0, 0))
            screen.blit(sound_label, (sound_label_x, sound_label_y))
            sound_down_rect = draw_button((sound_btn_left_x, sound_btn_y), "-")
            sound_up_rect = draw_button((sound_btn_right_x, sound_btn_y), "+")

            music_label = font.render(tr("music", percent=int(music_volume * 100)), True, (0, 0, 0))
            screen.blit(music_label, (music_label_x, music_label_y))
            music_down_rect = draw_button((music_btn_left_x, music_btn_y), "-")
            music_up_rect = draw_button((music_btn_right_x, music_btn_y), "+")

            back_button_rect = draw_button(back_pos, tr("back"))

        # Game
        elif screen_state == "game":
            # Back button
            back_button_rect = draw_button(back_pos, tr("back"))

            # Bird spawn
            if random.randint(1, 50) == 1:
                birds.append([WIDTH, random.randint(50, HEIGHT - 100)])

            # Coin spawn
            if random.randint(1, 150) == 1:
                coins.append([WIDTH, random.randint(50, HEIGHT - 60)])

            # Drawing birds
            heli_rect = pygame.Rect(helicopter_x, helicopter_y, 100, 100)
            for bird in birds[:]:
                bird[0] -= bird_speed
                screen.blit(bird1_img, (bird[0], bird[1]))
                bird_rect = pygame.Rect(bird[0], bird[1], 80, 80)
                if heli_rect.colliderect(bird_rect):
                    if bird in birds:
                        birds.remove(bird) 
                    hp -= 1  
                    if hp <= 0:
                        exploding = True
                        explosion_timer = pygame.time.get_ticks()
                        explosion_sound.play()
                if bird[0] < -100: 
                    if bird in birds:
                        birds.remove(bird)

            # Drawing coins
            for coin in coins[:]:
                coin[0] -= coin_speed
                screen.blit(coin_icon, (coin[0], coin[1]))
                coin_rect = pygame.Rect(coin[0], coin[1], 60, 60)
                if heli_rect.colliderect(coin_rect):
                    coins_collected += 1
                    coin_collect_sound.play()
                    coins.remove(coin)
                if coin[0] < -100:
                    coins.remove(coin)

            # Helicopter / explosion
            if exploding:
                screen.blit(explosion_img, (helicopter_x, helicopter_y))
                if pygame.time.get_ticks() - explosion_timer > 1000:
                    if coins_collected > best_score:
                        best_score = coins_collected
                        save_config()
                    explosion_sound.stop()
                    music_game.stop()
                    reset_game()
                    screen_state = "menu"
                    music_menu.play(-1)
            else:
                screen.blit(helicopter_img, (helicopter_x, helicopter_y))

            # Hp
            for i in range(hp):
                screen.blit(heart_img, (10 + i * 50, 10))

            # Counting coins
            coin_text = font.render(tr("coins", count=coins_collected), True, (0, 0, 0))
            screen.blit(coin_text, (WIDTH - coin_text.get_width() - 20, 10))

        pygame.display.flip()
        clock.tick(60)

        await asyncio.sleep(0)

asyncio.run(main())
pygame.quit()
