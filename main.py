# Импортируем библиотеки.
import pygame 
import sys
import random

# Инициализация
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN) 
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Hileckopter")
clock = pygame.time.Clock()

# Цвета
SKY_BLUE = (135, 206, 250)

# Иконка приложения
icon_image = pygame.image.load("Картинки/Иконка.ico").convert_alpha()
pygame.display.set_icon(icon_image) 

# Загрузка ресурсов
cloud_image = pygame.image.load("Картинки/Облако.png").convert_alpha() 
coin_icon = pygame.transform.scale(pygame.image.load("Картинки/Монета.png"), (60, 60)).convert_alpha()
helicopter_img = pygame.transform.scale(pygame.image.load("Картинки/Верталёт.png"), (100, 100)).convert_alpha()
explosion_img = pygame.transform.scale(pygame.image.load("Картинки/Взрыв.png"), (100, 100)).convert_alpha()
bird_img = pygame.transform.scale(pygame.image.load("Картинки/Птица.png"), (80, 80)).convert_alpha()
heart_img = pygame.transform.scale(pygame.image.load("Картинки/Сердечко.png"), (40, 40)).convert_alpha()

# Музыка
coin_collect_sound = pygame.mixer.Sound("Музыка/Звук.монет.wav")
music_menu = pygame.mixer.Sound("Музыка/Музыка.меню.wav")
explosion_sound = pygame.mixer.Sound("Музыка/Взрыв.wav")
click = pygame.mixer.Sound("Музыка/Клик.wav")
music_game = pygame.mixer.Sound("Музыка/Mузыка_игры.mp3")

# Шрифт
font = pygame.font.SysFont("Courier New", 30)

# Облака
cloud_width = cloud_image.get_width()
cloud_x1 = 0
cloud_x2 = cloud_width
cloud_y = random.randint(50, 450) 
cloud_speed = 1 

# Позиции кнопок
play_pos = (WIDTH // 2, HEIGHT // 4)
settings_pos = (WIDTH // 2, HEIGHT // 4 + 150)
exit_pos = (WIDTH // 2, HEIGHT // 4 + 300)
back_pos = (WIDTH // 2, HEIGHT - 150)

# Состояния игры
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

# Птицы
birds = []
bird_speed = 6

# Монеты на поле
coins = []
coin_speed = 4

# Хп
hp = 3

# Взрыв
exploding = False
explosion_timer = 0

# Заглушки для кнопок
play_rect = pygame.Rect(0, 0, 0, 0)
settings_rect = pygame.Rect(0, 0, 0, 0)
exit_rect = pygame.Rect(0, 0, 0, 0)
back_button_rect = pygame.Rect(0, 0, 0, 0)

# Кнопка.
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

# Фон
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

# Сброс игры
def reset_game(): 
    global helicopter_y, birds, coins, exploding, hp, coins_collected
    hp = 3
    coins_collected = 0
    helicopter_y = HEIGHT // 2
    birds = []
    coins = []
    exploding = False

# Музыка меню
music_menu.play(-1)

# Главный цикл
running = True
while running:
    mouse_pos = pygame.mouse.get_pos()
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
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
                    pygame.time.delay(120)
                    pygame.quit()
                    sys.exit()  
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

    # Управление вертолётом
    if screen_state == "game" and not exploding:
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            helicopter_y -= helicopter_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            helicopter_y += helicopter_speed
        helicopter_y = max(0, min(HEIGHT - 100, helicopter_y))

    # Отрисовка
    draw_background()
    update_clouds()

    # Меню
    if screen_state == "menu":
        record_text = font.render(f"Рекорд: {best_score}", True, (0, 0, 0))
        screen.blit(record_text, (20, 20))
        play_rect = draw_button(play_pos, "Играть")
        settings_rect = draw_button(settings_pos, "Настройки")
        exit_rect = draw_button(exit_pos, "Выход")

    # Экран настроек
    elif screen_state == "settings":
        text = font.render("В разработке...", True, (0, 0, 0))
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 3))
        back_button_rect = draw_button(back_pos, "Назад")

    # Игра
    elif screen_state == "game":
        # Кнопка назад
        back_button_rect = draw_button(back_pos, "Назад")

        # Спавн птиц
        if random.randint(1, 50) == 1:
            birds.append([WIDTH, random.randint(50, HEIGHT - 100)])

        # Спавн монет
        if random.randint(1, 150) == 1:
            coins.append([WIDTH, random.randint(50, HEIGHT - 60)])

        # Отрисовка птиц
        heli_rect = pygame.Rect(helicopter_x, helicopter_y, 100, 100)
        for bird in birds[:]:
            bird[0] -= bird_speed
            screen.blit(bird_img, (bird[0], bird[1]))
            bird_rect = pygame.Rect(bird[0], bird[1], 80, 80)
            if heli_rect.colliderect(bird_rect):
                birds.remove(bird) 
                hp -= 1  
                if hp <= 0:
                    exploding = True
                    explosion_timer = pygame.time.get_ticks()
                    explosion_sound.play()
            if bird[0] < -100: 
                birds.remove(bird)

        # Отрисовка монет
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

        # Вертолёт / взрыв
        if exploding:
            screen.blit(explosion_img, (helicopter_x, helicopter_y))
            if pygame.time.get_ticks() - explosion_timer > 1000:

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

        # Хп
        for i in range(hp):
            screen.blit(heart_img, (10 + i * 50, 10))

        # Счёт монет
        coin_text = font.render(f"Монеты: {coins_collected}", True, (0, 0, 0))
        screen.blit(coin_text, (WIDTH - coin_text.get_width() - 20, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
