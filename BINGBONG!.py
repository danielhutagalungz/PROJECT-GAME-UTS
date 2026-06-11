import pygame
import random

pygame.init()

# Inisialisasi mixer dengan parameter eksplisit supaya kompatibel di semua OS
try:
    pygame.mixer.quit()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
except Exception as e:
    print(f"[MIXER] Gagal init: {e}")

# --- Load musik latar ---
MUSIC_AVAILABLE = False
try:
    pygame.mixer.music.load("bgsound.ogg")
    pygame.mixer.music.set_volume(0.3)
    MUSIC_AVAILABLE = True
    print("[SUARA] bgsound.ogg berhasil dimuat")
except Exception as e:
    print(f"[SUARA] bgsound.ogg gagal: {e}")

# --- Load sound effect ---
HIT_SOUND_AVAILABLE = False
hit_sound = None
try:
    hit_sound = pygame.mixer.Sound("hit.wav")
    hit_sound.set_volume(1.0)
    HIT_SOUND_AVAILABLE = True
    print("[SUARA] hit.wav berhasil dimuat")
except Exception as e:
    print(f"[SUARA] hit.wav gagal: {e}")

# --- Layar ---
WIDTH = 800
HEIGHT = 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BINGBONG!")

try:
    icon = pygame.image.load("pong.png")
    pygame.display.set_icon(icon)
except:
    pass

# --- Warna ---
WHITE   = (255, 255, 255)
BLUE    = (0,   120, 255)
RED     = (220,  30,  30)
BLACK   = (0,     0,   0)
GREEN   = (0,   220,   0)
YELLOW  = (255, 220,   0)
GRAY    = (60,   60,  60)
DGRAY   = (30,   30,  30)
CYAN    = (0,   200, 220)
ORANGE  = (255, 140,   0)

# --- Font ---
font     = pygame.font.SysFont("consolas", 28)
bigfont  = pygame.font.SysFont("consolas", 52)
smallfont = pygame.font.SysFont("consolas", 22)

clock = pygame.time.Clock()


# ─────────────────────────────────────────────
#  HELPER: gambar teks dengan bayangan
# ─────────────────────────────────────────────
def draw_text(surf, text, f, color, x, y, shadow=True, center=False):
    lbl = f.render(text, True, color)
    if center:
        x -= lbl.get_width() // 2
        y -= lbl.get_height() // 2
    if shadow:
        sh = f.render(text, True, BLACK)
        surf.blit(sh, (x + 2, y + 2))
    surf.blit(lbl, (x, y))


# ─────────────────────────────────────────────
#  INPUT USERNAME
# ─────────────────────────────────────────────
def input_username(screen, prompt, color):
    """Layar input teks sederhana. Kembalikan string nama."""
    name = ""
    active = True
    while active:
        clock.tick(60)
        screen.fill(DGRAY)

        # panel
        pygame.draw.rect(screen, GRAY, (150, 160, 500, 180), border_radius=16)
        pygame.draw.rect(screen, color, (150, 160, 500, 180), 3, border_radius=16)

        draw_text(screen, prompt, font, color, WIDTH//2, 190, center=True)
        draw_text(screen, name + "|", bigfont, WHITE, WIDTH//2, 225, center=True)
        draw_text(screen, "Press ENTER to confirm", smallfont, GRAY, WIDTH//2, 305, center=True)

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN and len(name) > 0:
                    active = False
                elif e.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif e.key in (pygame.K_LSHIFT, pygame.K_RSHIFT,
                               pygame.K_CAPSLOCK, pygame.K_ESCAPE):
                    pass
                else:
                    if len(name) < 12:
                        name += e.unicode
    return name


# ─────────────────────────────────────────────
#  MENU UTAMA
# ─────────────────────────────────────────────
def menu_utama():
    """Pilih mode: vs BOT atau vs PLAYER. Kembalikan ('bot'|'pvp', p1, p2, diff)"""
    options = ["VS BOT", "1v1 LOKAL", "KELUAR"]
    selected = 0

    # Mulai musik dari menu, cegah double-play
    if MUSIC_AVAILABLE and not pygame.mixer.music.get_busy():
        pygame.mixer.music.play(-1)

    while True:
        clock.tick(60)

        # Background
        screen.fill(DGRAY)
        pygame.draw.rect(screen, BLUE,  (0, 0, WIDTH//2, HEIGHT))
        pygame.draw.rect(screen, RED,   (WIDTH//2, 0, WIDTH//2, HEIGHT))

        # Judul
        draw_text(screen, "BINGBONG!", bigfont, YELLOW, WIDTH//2, 80, center=True)
        draw_text(screen, "Pilih Mode Permainan", font, WHITE, WIDTH//2, 145, center=True)

        for i, opt in enumerate(options):
            col = YELLOW if i == selected else WHITE
            prefix = "> " if i == selected else "  "
            draw_text(screen, prefix + opt, bigfont if i == selected else font,
                      col, WIDTH//2, 210 + i * 65, center=True)

        draw_text(screen, "UP/DOWN: pilih   ENTER: lanjut", smallfont,
                  (180,180,180), WIDTH//2, HEIGHT - 30, center=True)

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif e.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif e.key == pygame.K_RETURN:
                    choice = options[selected]
                    if choice == "KELUAR":
                        pygame.quit(); exit()
                    elif choice == "VS BOT":
                        diff = pilih_difficulty()
                        p1 = input_username(screen, "Nama Pemain:", BLUE)
                        return "bot", p1, "BOT", diff
                    else:  # 1v1
                        diff = pilih_difficulty()
                        p1 = input_username(screen, "Nama Pemain 1 (KIRI):", BLUE)
                        p2 = input_username(screen, "Nama Pemain 2 (KANAN):", RED)
                        return "pvp", p1, p2, diff


# ─────────────────────────────────────────────
#  PILIH DIFFICULTY
# ─────────────────────────────────────────────
def pilih_difficulty():
    levels = ["MUDAH", "SEDANG", "SULIT"]
    descs  = ["Bot lambat, bola pelan", "Bot normal, bola sedang", "Bot cepat, bola kencang"]
    colors = [GREEN, YELLOW, RED]
    selected = 1

    while True:
        clock.tick(60)
        screen.fill(DGRAY)

        draw_text(screen, "PILIH KESULITAN", bigfont, YELLOW, WIDTH//2, 60, center=True)

        for i, lvl in enumerate(levels):
            bx, by = WIDTH//2 - 180, 150 + i * 100
            bw, bh = 360, 75
            col = colors[i]
            alpha = 255 if i == selected else 120
            pygame.draw.rect(screen, (col[0]//3, col[1]//3, col[2]//3),
                             (bx, by, bw, bh), border_radius=12)
            border_w = 4 if i == selected else 2
            pygame.draw.rect(screen, col, (bx, by, bw, bh), border_w, border_radius=12)

            draw_text(screen, lvl,  bigfont if i == selected else font,
                      col, WIDTH//2, by + 12, center=True)
            draw_text(screen, descs[i], smallfont, WHITE, WIDTH//2, by + 47, center=True)

        draw_text(screen, "UP/DOWN: pilih   ENTER: konfirmasi",
                  smallfont, (180,180,180), WIDTH//2, HEIGHT - 30, center=True)

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    selected = (selected - 1) % len(levels)
                elif e.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(levels)
                elif e.key == pygame.K_RETURN:
                    return levels[selected]


# ─────────────────────────────────────────────
#  LAYAR GAME OVER
# ─────────────────────────────────────────────
def game_over_screen(p1_name, p2_name, p1_score, p2_score):
    if p1_score > p2_score:
        winner = p1_name
        winner_col = BLUE
    elif p2_score > p1_score:
        winner = p2_name
        winner_col = RED
    else:
        winner = "SERI"
        winner_col = YELLOW

    clock_go = pygame.time.Clock()
    t = 0
    while t < 4.0:
        dt = clock_go.tick(60) / 1000
        t += dt
        screen.fill(DGRAY)

        draw_text(screen, "GAME OVER", bigfont, RED, WIDTH//2, 110, center=True)
        if winner == "SERI":
            draw_text(screen, "SERI!", bigfont, YELLOW, WIDTH//2, 185, center=True)
        else:
            draw_text(screen, f"{winner} MENANG!", bigfont, winner_col,
                      WIDTH//2, 185, center=True)

        draw_text(screen, f"{p1_name}: {p1_score}  vs  {p2_name}: {p2_score}",
                  font, WHITE, WIDTH//2, 270, center=True)

        bar_w = int((4.0 - t) / 4.0 * 400)
        pygame.draw.rect(screen, GRAY, (WIDTH//2 - 200, 340, 400, 12), border_radius=6)
        pygame.draw.rect(screen, CYAN, (WIDTH//2 - 200, 340, bar_w, 12), border_radius=6)
        draw_text(screen, "Kembali ke menu...", smallfont, (180,180,180),
                  WIDTH//2, 365, center=True)
        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); exit()


# ─────────────────────────────────────────────
#  PARAMETER BERDASARKAN DIFFICULTY
# ─────────────────────────────────────────────
def get_params(diff):
    if diff == "MUDAH":
        return dict(ball_spd=4, bot_spd=2.5, bot_accel=0.000015,
                    ball_accel=0.010, game_time=40)
    elif diff == "SEDANG":
        return dict(ball_spd=5, bot_spd=3.5, bot_accel=0.000030,
                    ball_accel=0.017, game_time=40)
    else:  # SULIT
        return dict(ball_spd=7, bot_spd=5.0, bot_accel=0.000060,
                    ball_accel=0.025, game_time=40)


# ─────────────────────────────────────────────
#  GAME LOOP UTAMA
# ─────────────────────────────────────────────
def run_game(mode, p1_name, p2_name, diff):
    p = get_params(diff)

    # Paddle
    PW, PH = 15, 100

    p1_x, p1_y = 50, HEIGHT//2 - PH//2
    p2_x, p2_y = WIDTH - 65, HEIGHT//2 - PH//2
    P_SPEED = 6

    # Bot
    bot_speed    = p["bot_spd"]
    bot_max_spd  = 11 if diff == "SULIT" else 9

    # Bola
    ball_r = 10
    bx     = float(WIDTH//2)
    by     = float(HEIGHT//2)
    bsx    = p["ball_spd"] * random.choice([-1, 1])
    bsy    = p["ball_spd"] * random.choice([-1, 1])

    # Skor & timer
    p1_score = 0
    p2_score = 0
    total_waktu = 0.0

    diff_colors = {"MUDAH": GREEN, "SEDANG": YELLOW, "SULIT": RED}
    d_col = diff_colors[diff]

    running = True
    while running:
        dt = min(clock.tick(60), 50)
        total_waktu += dt / 1000

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False

        keys = pygame.key.get_pressed()

        # ── Player 1: W / S ──
        if keys[pygame.K_w] and p1_y > 0:
            p1_y -= P_SPEED
        if keys[pygame.K_s] and p1_y < HEIGHT - PH:
            p1_y += P_SPEED

        # ── Player 2 (PvP: ↑↓ | Bot: AI) ──
        if mode == "pvp":
            if keys[pygame.K_UP] and p2_y > 0:
                p2_y -= P_SPEED
            if keys[pygame.K_DOWN] and p2_y < HEIGHT - PH:
                p2_y += P_SPEED
        else:
            # Bot AI
            bot_speed = min(p["bot_spd"] + total_waktu * p["bot_accel"], bot_max_spd)
            center_bot = p2_y + PH / 2
            if center_bot < by:
                p2_y += bot_speed
            elif center_bot > by:
                p2_y -= bot_speed

        # ── Gerak bola ──
        spd_mult = 1 + total_waktu * p["ball_accel"]
        bx += bsx * spd_mult
        by += bsy * spd_mult

        # Pantul atas/bawah
        if by - ball_r <= 0:
            by = ball_r; bsy = abs(bsy)
        if by + ball_r >= HEIGHT:
            by = HEIGHT - ball_r; bsy = -abs(bsy)

        # Rect tabrakan
        r_p1   = pygame.Rect(p1_x, p1_y, PW, PH)
        r_p2   = pygame.Rect(p2_x, p2_y, PW, PH)
        r_ball = pygame.Rect(bx - ball_r, by - ball_r, ball_r*2, ball_r*2)

        if r_p1.colliderect(r_ball):
            bsx = abs(bsx)
            # sedikit variasi sudut
            offset = (by - (p1_y + PH/2)) / (PH/2)
            bsy += offset * 1.5
            if HIT_SOUND_AVAILABLE:
                hit_sound.play()

        if r_p2.colliderect(r_ball):
            bsx = -abs(bsx)
            offset = (by - (p2_y + PH/2)) / (PH/2)
            bsy += offset * 1.5
            if HIT_SOUND_AVAILABLE:
                hit_sound.play()

        # Batasi kecepatan vertikal bola agar tidak liar
        bsy = max(-12, min(12, bsy))

        # ── Skor ──
        def reset_ball():
            nonlocal bx, by, bsx, bsy
            bx = float(WIDTH//2)
            by = float(HEIGHT//2)
            bsx = p["ball_spd"] * random.choice([-1, 1])
            bsy = p["ball_spd"] * random.choice([-1, 1])

        if bx - ball_r <= 0:
            p2_score += 1
            reset_ball()

        if bx + ball_r >= WIDTH:
            p1_score += 1
            reset_ball()

        # ── Gambar ──
        screen.fill(BLACK)

        # Garis tengah
        for yy in range(0, HEIGHT, 20):
            pygame.draw.rect(screen, GRAY, (WIDTH//2 - 2, yy, 4, 10))

        # Paddle
        pygame.draw.rect(screen, BLUE, r_p1, border_radius=5)
        pygame.draw.rect(screen, RED,  r_p2, border_radius=5)

        # Bola
        pygame.draw.circle(screen, WHITE, (int(bx), int(by)), ball_r)
        pygame.draw.circle(screen, CYAN,  (int(bx), int(by)), ball_r - 3)

        # Timer bar
        sisa = max(0, p["game_time"] - total_waktu)
        bar_frac = sisa / p["game_time"]
        bar_col = GREEN if bar_frac > 0.5 else (YELLOW if bar_frac > 0.25 else RED)
        pygame.draw.rect(screen, DGRAY, (WIDTH//2 - 100, 8, 200, 16), border_radius=8)
        pygame.draw.rect(screen, bar_col,
                         (WIDTH//2 - 100, 8, int(200 * bar_frac), 16), border_radius=8)

        # Waktu teks
        draw_text(screen, f"{sisa:.0f}s", smallfont, WHITE, WIDTH//2, 28, center=True)

        # Nama & skor atas
        draw_text(screen, f"{p1_name}: {p1_score}", font, BLUE, 20, 8)
        sc2 = font.render(f"{p2_name}: {p2_score}", True, RED)
        screen.blit(sc2, (WIDTH - sc2.get_width() - 20, 8))

        # Label difficulty (kiri bawah)
        draw_text(screen, diff, smallfont, d_col, 10, HEIGHT - 28)

        # Label kontrol (kanan bawah)
        if mode == "pvp":
            draw_text(screen, "P1:W/S  P2:↑↓  ESC:menu",
                      smallfont, GRAY, WIDTH - 10 - smallfont.size("P1:W/S  P2:↑↓  ESC:menu")[0],
                      HEIGHT - 28)
        else:
            draw_text(screen, "W/S: gerak  ESC: menu",
                      smallfont, GRAY,
                      WIDTH - 10 - smallfont.size("W/S: gerak  ESC: menu")[0],
                      HEIGHT - 28)

        # ── Game Over ──
        if total_waktu >= p["game_time"]:
            pygame.display.update()
            game_over_screen(p1_name, p2_name, p1_score, p2_score)
            running = False

        pygame.display.update()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
while True:
    mode, p1_name, p2_name, diff = menu_utama()
    run_game(mode, p1_name, p2_name, diff)