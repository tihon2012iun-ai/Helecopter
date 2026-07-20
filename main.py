# # Imports
from  pygame import *
# import sys
import random 

# Initialization
WIDTH, HEIGHT = 1280, 720
screen = display.set_mode((WIDTH, HEIGHT))
WIDTH, HEIGHT = screen.get_size()
display.set_caption("Hileckopter")
clock = time.Clock()
init()

# Colors
SKY_BLUE = (135, 206, 250)

# Application icon
# icon_image = image.load("Images/Icon.ico").convert_alpha()
# display.set_icon(icon_image) 

# Loading resources
cloud_image = image.load("Images/Cloud.png").convert_alpha() 
coin_icon = transform.scale(image.load("Images/Coin.png"), (60, 60)).convert_alpha()
helicopter_img = transform.scale(image.load("Images/Helicopter.png"), (100, 100)).convert_alpha()
explosion_img = transform.scale(image.load("Images/Explosion.png"), (100, 100)).convert_alpha()
bird1_img = transform.scale(image.load("Images/Bird1.png"), (80, 80)).convert_alpha()
heart_img = transform.scale(image.load("Images/Heart.png"), (40, 40)).convert_alpha()

# Music
mixer.init()
coin_collect_sound = mixer.Sound("Music/Sound_coins.wav")
music_menu = mixer.Sound("Music/Music_menu.wav")
explosion_sound = mixer.Sound("Music/Explosion.wav")
click = mixer.Sound("Music/Сlick.wav")
music_game = mixer.Sound("Music/Music_game.mp3")

# Font
font = font.SysFont("Courier New", 30)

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
try:
    with open("record.txt", "r") as file:
        best_score = int(file.read())
except:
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
play_rect = Rect(0, 0, 0, 0)
settings_rect = Rect(0, 0, 0, 0)
exit_rect = Rect(0, 0, 0, 0)
back_button_rect = Rect(0, 0, 0, 0)

# Button
def draw_button(pos, text):

    text_surf = font.render(text, True, (0, 0, 0))
    w, h = text_surf.get_width() + 40, text_surf.get_height() + 20
    rect = Rect(pos[0] - w // 2, pos[1] - h // 2, w, h)

    mouse_pos = mouse.get_pos()
    if rect.collidepoint(mouse_pos):
        color = (200, 200, 200)
    else:
        color = (180, 180, 180)

    draw.rect(screen, color, rect, border_radius=15)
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
running = True
while running:
    mouse_pos = mouse.get_pos()
    keys = key.get_pressed()

    for e in event.get():
        if e.type == QUIT:
            running = False
        elif e.type == MOUSEBUTTONDOWN:
            if screen_state == "menu":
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
                    time.delay(120)
                    running = False
            elif screen_state == "settings":
                if back_button_rect.collidepoint(mouse_pos):
                    click.play()
                    screen_state = "menu"
            elif screen_state == "game":
                if back_button_rect.collidepoint(mouse_pos):
                    click.play()
                    if coins_collected > best_score:
                        best_score = coins_collected
                        with open("record.txt", "w") as file:
                            file.write(str(best_score))
                    reset_game()
                    screen_state = "menu"
                    music_menu.play(-1)
                    music_game.stop()

    # Helicopter control
    if screen_state == "game" and not exploding:
        if keys[K_w] or keys[K_UP]:
            helicopter_y -= helicopter_speed
        if keys[K_s] or keys[K_DOWN]:
            helicopter_y += helicopter_speed
        helicopter_y = max(0, min(HEIGHT - 100, helicopter_y))

    # Drawing
    draw_background()
    update_clouds()

    # Menu
    if screen_state == "menu":
        record_text = font.render(f"Рекорд: {best_score}", True, (0, 0, 0))
        screen.blit(record_text, (20, 20))
        play_rect = draw_button(play_pos, "Играть")
        settings_rect = draw_button(settings_pos, "Настройки")
        exit_rect = draw_button(exit_pos, "Выход")

    # Settings screen
    elif screen_state == "settings":
        text = font.render("В разработке...", True, (0, 0, 0))
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 3))
        back_button_rect = draw_button(back_pos, "Назад")

    # Game
    elif screen_state == "game":
        # Back button
        back_button_rect = draw_button(back_pos, "Назад")

        # Bird spawn
        if random.randint(1, 50) == 1:
            birds.append([WIDTH, random.randint(50, HEIGHT - 100)])

        # Coin spawn
        if random.randint(1, 150) == 1:
            coins.append([WIDTH, random.randint(50, HEIGHT - 60)])

        # Drawing birds
        heli_rect = Rect(helicopter_x, helicopter_y, 100, 100)
        for bird in birds[:]:
            bird[0] -= bird_speed
            screen.blit(bird1_img, (bird[0], bird[1]))
            bird_rect = Rect(bird[0], bird[1], 80, 80)
            if heli_rect.colliderect(bird_rect):
                birds.remove(bird) 
                hp -= 1  
                if hp <= 0:
                    exploding = True
                    explosion_timer = time.get_ticks()
                    explosion_sound.play()
            if bird[0] < -100: 
                birds.remove(bird)

        # Drawing coins
        for coin in coins[:]:
            coin[0] -= coin_speed
            screen.blit(coin_icon, (coin[0], coin[1]))
            coin_rect = Rect(coin[0], coin[1], 60, 60)
            if heli_rect.colliderect(coin_rect):
                coins_collected += 1
                coin_collect_sound.play()
                coins.remove(coin)
            if coin[0] < -100:
                coins.remove(coin)

        # Helicopter / explosion
        if exploding:
            screen.blit(explosion_img, (helicopter_x, helicopter_y))
            if time.get_ticks() - explosion_timer > 1000:

                if coins_collected > best_score:
                    best_score = coins_collected
                    with open("record.txt", "w") as file:
                        file.write(str(best_score))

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
        coin_text = font.render(f"Монеты: {coins_collected}", True, (0, 0, 0))
        screen.blit(coin_text, (WIDTH - coin_text.get_width() - 20, 10))

    display.flip()
    clock.tick(60)
