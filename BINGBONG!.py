import pygame   
import random
import time

pygame.init()
pygame.mixer.init()
pygame.mixer.music.load("bgsound.ogg")
pygame.mixer.music.set_volume(0.3)
# Ukuran layar
WIDTH = 800
HEIGHT = 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BINGBONG!")
icon = pygame.image.load("pong.png")
pygame.display.set_icon(icon)

# Warna
WHITE = (255,255,255)
BLUE = (0,0,255)
RED = (255,0,0)
BLACK = (0,0,0)
GREEN = (0,255,0)

# Pengaturan font
font = pygame.font.SysFont(None, 35)
bigfont = pygame.font.SysFont(None, 65)
#sound efect
hit_sound = pygame.mixer.Sound("hit.wav")


def menu(screen, font, menu=["Main", "Keluar"]):
    selected = 0
    clock_menu = pygame.time.Clock()
    running = True
    if running:
        pygame.mixer.music.play(-1)
        total_waktu = 0

    while running:
        time_menu = clock_menu.tick(60) 

        # Render menu
        pygame.draw.rect(screen, BLUE, (0, 0, WIDTH//2, HEIGHT))   # kiri merah
        pygame.draw.rect(screen, RED, (WIDTH//2, 0, WIDTH//2, HEIGHT))  # kanan biru
        welcome_text = bigfont.render("WELCOME T", True, (255, 255, 0))
        welcome_text2 = bigfont.render("O BINGBONG!", True, (255, 255, 255))

        screen.blit(welcome_text, (126, 100))
        screen.blit(welcome_text2, (404, 100))

        for i, text in enumerate(menu):
            display_text = text
            color = (255,255,255)
            if i == selected:
                display_text = "> " + text
                color = (255,255,0)
            label = bigfont.render(display_text, True, color)
            screen.blit(label, (300, 200 + i*40))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False  # anggap quit = selesai
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected -= 1
                elif event.key == pygame.K_DOWN:
                    selected += 1
                elif event.key == pygame.K_RETURN:
                    choice = menu[selected].lower()
                    if choice == "main":
                        return True
                    else:
                        return False
        selected %= len(menu)


# Player
player_width = 15
player_height = 100
player_x = 50
player_y = HEIGHT // 2 - player_height // 2
player_speed = 5

# Enemy()
bot_width = 15
bot_height = 100
bot_x = WIDTH - 65
bot_y = HEIGHT // 2 - bot_height // 2
bot_speed = 3  # pelan supaya bisa dikalahkan
bot_speedup = 0.00005

# Bola
ball_radius = 10
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_speed_x = 5 * random.choice([-1,1])
ball_speed_y = 5 * random.choice([-1,1])

# Skor
player_score = 0
bot_score = 0

clock = pygame.time.Clock()
running = menu(screen,font)
if running:
    pygame.mixer.music.play(-1)
    total_waktu = 0
    clock = pygame.time.Clock()

while running:
    dt = clock.tick(60)
    dt = min(dt, 50)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Kontrol pemain
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP] and player_y > 0:
        player_y -= player_speed
    if keys[pygame.K_DOWN] and player_y < HEIGHT - player_height:
        player_y += player_speed

    # Update bot speed seiring waktu
    bot_speed = bot_speed + total_waktu * bot_speedup
    # (opsional) batasi maksimal speed supaya tidak mustahil
    bot_speed = min(bot_speed, 10)


    # Bot sederhana mengikuti bola
    if bot_y + bot_height / 2 < ball_y:
        bot_y += bot_speed
    elif bot_y + bot_height / 2 > ball_y:
        bot_y -= bot_speed

    # Gerakan bola
    speed_multiplier = 1 + (total_waktu * 0.017)

    ball_x += ball_speed_x * speed_multiplier
    ball_y += ball_speed_y * speed_multiplier

    # Pantulan atas/bawah
    if ball_y - ball_radius <= 0 or ball_y + ball_radius >= HEIGHT:
        ball_speed_y = -ball_speed_y

    # Paddle rect
    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
    bot_rect = pygame.Rect(bot_x, bot_y, bot_width, bot_height)
    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius,
                            ball_radius*2, ball_radius*2)

    # Tabrakan dengan paddle pemain
    if player_rect.colliderect(ball_rect):
        ball_speed_x = abs(ball_speed_x)  # pantul ke kanan
        hit_sound.play()

    # Tabrakan dengan paddle bot
    if bot_rect.colliderect(ball_rect):
        ball_speed_x = -abs(ball_speed_x)  # pantul ke kiri
        hit_sound.play()
        
    

    # Skor
    if ball_x - ball_radius <= 0:
        bot_score += 1
        # Reset bola
        ball_x = WIDTH // 2
        ball_y = HEIGHT // 2
        ball_speed_x = 5 * random.choice([-1,1])
        ball_speed_y = 5 * random.choice([-1,1])

    if ball_x + ball_radius >= WIDTH:
        player_score += 1
        # Reset bola
        ball_x = WIDTH // 2
        ball_y = HEIGHT // 2
        ball_speed_x = 5 * random.choice([-1,1])
        ball_speed_y = 5 * random.choice([-1,1])

    # Gambar layar
    screen.fill(BLACK)
    pygame.draw.rect(screen, BLUE, player_rect)
    pygame.draw.rect(screen, RED, bot_rect)
    pygame.draw.circle(screen, WHITE, (ball_x, ball_y), ball_radius)

    total_waktu += dt/1000 
    time_text = f" {total_waktu:.0f} "
    time_label = font.render(time_text, True, WHITE)
    screen.blit(time_label, (WIDTH//2 - 5,10))

    # Tampilkan skor
    score_text = font.render(f"PLAYER: {player_score}  BOT: {bot_score}", True, WHITE)
    screen.blit(score_text, (WIDTH//2 - 100, 460))

    if (total_waktu >= 40):
        end_text = bigfont.render("GAME OVER", True, RED)
        screen.blit(end_text,(WIDTH//2-120,HEIGHT//2-10))
        player_score = player_score
        bot_score = bot_score
        pygame.display.update()
        pygame.time.wait(2700)
        running = False
        

    pygame.display.update()

pygame.quit()

print(f'''SKOR: 
PLAYER={player_score} BOT= {bot_score} ''')