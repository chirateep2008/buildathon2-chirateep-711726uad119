import random
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
canvas = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("Astro Dodge: Shield & Rush")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
small_font = pygame.font.SysFont(None, 26)
big_font = pygame.font.SysFont(None, 72)

# Moving starfield background
stars = [
    [random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 4)]
    for _ in range(75)
]

player = pygame.Rect(WIDTH // 2 - 22, HEIGHT - 85, 44, 48)
player_speed = 6
meteors = []
energy_stars = []
shields = []
particles = []
popups = []

spawn_timer = 0
score = 0
high_score = 0
lives = 3
combo = 0
level = 1
level_banner_timer = 0
shield_timer = 0
invuln_timer = 0
shake_timer = 0
paused = False
state = "start"  # "start", "playing", "gameover"


def spawn_particles(x, y, color, count=14):
    for _ in range(count):
        particles.append({
            "x": float(x),
            "y": float(y),
            "vx": random.uniform(-3.5, 3.5),
            "vy": random.uniform(-3.5, 3.5),
            "life": random.randint(18, 32),
            "color": color,
            "size": random.randint(2, 5),
        })


def spawn_popup(x, y, text, color):
    popups.append({"x": float(x), "y": float(y), "text": text, "color": color, "life": 42})


def draw_star_shape(surface, cx, cy, outer=14, inner=5):
    pts = [
        (cx, cy - outer), (cx + inner, cy - inner),
        (cx + outer, cy), (cx + inner, cy + inner),
        (cx, cy + outer), (cx - inner, cy + inner),
        (cx - outer, cy), (cx - inner, cy - inner),
    ]
    pygame.draw.polygon(surface, (255, 215, 0), pts)
    pygame.draw.circle(surface, (255, 255, 210), (cx, cy), 4)


def draw_spaceship(surface, rect):
    cx, top, left, right, bot = rect.centerx, rect.top, rect.left, rect.right, rect.bottom
    # Twin flame
    flame_h = random.randint(10, 20)
    pygame.draw.polygon(surface, (255, 110, 0), [(cx - 10, bot - 4), (cx + 10, bot - 4), (cx, bot + flame_h)])
    pygame.draw.polygon(surface, (255, 230, 90), [(cx - 5, bot - 4), (cx + 5, bot - 4), (cx, bot + flame_h - 6)])
    # Wings + Body
    pygame.draw.polygon(surface, (0, 145, 215), [(cx, top + 14), (left, bot), (right, bot)])
    pygame.draw.polygon(surface, (0, 220, 255), [(cx, top), (left + 8, bot - 4), (right - 8, bot - 4)])
    # Cockpit
    pygame.draw.circle(surface, (200, 250, 255), (cx, rect.centery - 2), 6)


def add_score(pts):
    global score, level, level_banner_timer
    score += pts
    new_level = 1 + score // 100
    if new_level > level:
        level = new_level
        level_banner_timer = 90


def reset_game():
    global spawn_timer, score, lives, combo, level
    global level_banner_timer, shield_timer, invuln_timer, shake_timer, paused
    player.topleft = (WIDTH // 2 - 22, HEIGHT - 85)
    meteors.clear()
    energy_stars.clear()
    shields.clear()
    particles.clear()
    popups.clear()
    spawn_timer = 0
    score = 0
    lives = 3
    combo = 0
    level = 1
    level_banner_timer = 0
    shield_timer = 0
    invuln_timer = 0
    shake_timer = 0
    paused = False


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == "start" and event.key == pygame.K_SPACE:
                reset_game()
                state = "playing"
            elif state == "playing" and event.key == pygame.K_p:
                paused = not paused
            elif state == "gameover" and event.key == pygame.K_r:
                reset_game()
                state = "playing"

    if not paused:
        star_boost = (level - 1) if state == "playing" else 0
        for s in stars:
            s[1] += s[2] + star_boost
            if s[1] > HEIGHT:
                s[0] = random.randint(0, WIDTH)
                s[1] = 0

    if state == "playing" and not paused:
        # Move spaceship
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.y -= player_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.y += player_speed
        player.clamp_ip(screen.get_rect())

        # Spawn meteors, stars & shield orbs
        spawn_timer += 1
        spawn_interval = max(11, 28 - (level - 1) * 3)
        if spawn_timer % spawn_interval == 0:
            size = random.randint(30, 50)
            r = size // 2
            meteors.append({
                "rect": pygame.Rect(random.randint(0, WIDTH - size), -size, size, size),
                "speed": random.randint(4, 6) + (level - 1),
                "c1": (random.randint(-r // 3, r // 3), random.randint(-r // 3, r // 3)),
                "c2": (random.randint(-r // 3, r // 3), random.randint(-r // 3, r // 3)),
            })
        if spawn_timer % 48 == 20:
            energy_stars.append({
                "rect": pygame.Rect(random.randint(0, WIDTH - 26), -26, 26, 26),
                "speed": 4 + (level - 1) // 2,
            })
        if spawn_timer % 240 == 0:
            shields.append({
                "rect": pygame.Rect(random.randint(0, WIDTH - 28), -28, 28, 28),
                "speed": 4,
            })
        if spawn_timer % 60 == 0:
            add_score(1)

        hitbox = player.inflate(-12, -12)
        pickup_box = player.inflate(10, 10)

        # Update shields
        for sh in shields[:]:
            sh["rect"].y += sh["speed"]
            if sh["rect"].top > HEIGHT:
                shields.remove(sh)
            elif pickup_box.colliderect(sh["rect"]):
                shields.remove(sh)
                shield_timer = 300
                spawn_particles(*sh["rect"].center, (80, 210, 255), 16)
                spawn_popup(player.centerx, player.top, "SHIELD!", (80, 220, 255))

        # Update meteors
        for m in meteors[:]:
            m["rect"].y += m["speed"]
            if m["rect"].top > HEIGHT:
                meteors.remove(m)
            elif hitbox.colliderect(m["rect"]):
                meteors.remove(m)
                if shield_timer > 0:
                    add_score(5)
                    spawn_particles(*m["rect"].center, (100, 220, 255), 18)
                    spawn_popup(m["rect"].centerx, m["rect"].centery, "+5 SMASH!", (120, 230, 255))
                elif invuln_timer == 0:
                    lives -= 1
                    combo = 0
                    invuln_timer = 60
                    shake_timer = 14
                    spawn_particles(*player.center, (255, 90, 60), 22)
                    spawn_popup(player.centerx, player.top, "-1 LIFE!", (255, 90, 90))

        # Update energy stars
        for e in energy_stars[:]:
            e["rect"].y += e["speed"]
            if e["rect"].top > HEIGHT:
                energy_stars.remove(e)
                combo = 0
            elif pickup_box.colliderect(e["rect"]):
                energy_stars.remove(e)
                combo += 1
                pts = 20 if combo >= 3 else 10
                add_score(pts)
                spawn_particles(*e["rect"].center, (255, 220, 60), 14)
                label = f"+{pts} x2!" if combo >= 3 else f"+{pts}"
                spawn_popup(e["rect"].centerx, e["rect"].centery, label, (255, 235, 90))

        # Update particles & popups
        for p in particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                particles.remove(p)

        for pop in popups[:]:
            pop["y"] -= 1.2
            pop["life"] -= 1
            if pop["life"] <= 0:
                popups.remove(pop)

        if level_banner_timer > 0:
            level_banner_timer -= 1
        if shield_timer > 0:
            shield_timer -= 1
        if invuln_timer > 0:
            invuln_timer -= 1

        if lives <= 0:
            high_score = max(high_score, score)
            state = "gameover"

    # Draw everything onto canvas
    canvas.fill((10, 12, 28))
    for s in stars:
        pygame.draw.circle(canvas, (200, 220, 255), (s[0], s[1]), s[2] // 2 + 1)

    if state == "start":
        title = big_font.render("ASTRO DODGE", True, (0, 220, 255))
        sub = small_font.render("Dodge Meteors  |  Collect Gold Stars  |  Grab Blue Shields", True, (220, 230, 255))
        controls = small_font.render("Move: Arrow Keys / WASD   |   Pause: P", True, (170, 185, 220))
        prompt = font.render("Press SPACE to Start", True, (255, 215, 0))
        canvas.blit(title, title.get_rect(center=(WIDTH // 2, 180)))
        canvas.blit(sub, sub.get_rect(center=(WIDTH // 2, 255)))
        canvas.blit(controls, controls.get_rect(center=(WIDTH // 2, 295)))
        canvas.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 375)))
        draw_spaceship(canvas, player)

    elif state == "playing":
        for e in energy_stars:
            draw_star_shape(canvas, *e["rect"].center)

        for sh in shields:
            cx, cy = sh["rect"].center
            pygame.draw.circle(canvas, (50, 150, 255), (cx, cy), 14)
            pygame.draw.circle(canvas, (200, 245, 255), (cx, cy), 8, 2)

        for m in meteors:
            cx, cy = m["rect"].center
            r = m["rect"].width // 2
            pygame.draw.circle(canvas, (150, 55, 45), (cx, cy), r)
            pygame.draw.circle(canvas, (215, 95, 60), (cx, cy), r - 3, 2)
            pygame.draw.circle(canvas, (105, 35, 30), (cx + m["c1"][0], cy + m["c1"][1]), max(3, r // 4))
            pygame.draw.circle(canvas, (105, 35, 30), (cx + m["c2"][0], cy + m["c2"][1]), max(2, r // 5))

        for p in particles:
            pygame.draw.circle(canvas, p["color"], (int(p["x"]), int(p["y"])), p["size"])

        if invuln_timer == 0 or (invuln_timer // 4) % 2 == 0:
            draw_spaceship(canvas, player)

        if shield_timer > 0:
            if shield_timer > 60 or (shield_timer // 6) % 2 == 0:
                pygame.draw.circle(canvas, (80, 200, 255), player.center, 36, 3)

        for pop in popups:
            txt = small_font.render(pop["text"], True, pop["color"])
            canvas.blit(txt, txt.get_rect(center=(int(pop["x"]), int(pop["y"]))))

        # HUD
        canvas.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (15, 15))
        canvas.blit(font.render(f"Level: {level}", True, (120, 230, 255)), (WIDTH // 2 - 50, 15))

        # Mini life triangles
        for i in range(lives):
            lx = WIDTH - 35 - i * 30
            pygame.draw.polygon(canvas, (255, 90, 110), [(lx, 18), (lx - 10, 38), (lx + 10, 38)])

        if combo >= 3:
            canvas.blit(font.render(f"2x COMBO! (x{combo})", True, (255, 230, 70)), (15, 52))
        if shield_timer > 0:
            sec = shield_timer // 60 + 1
            canvas.blit(font.render(f"SHIELD: {sec}s", True, (80, 200, 255)), (WIDTH - 160, 52))

        if level_banner_timer > 0:
            lvl_text = big_font.render(f"LEVEL {level}!", True, (0, 255, 180))
            canvas.blit(lvl_text, lvl_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        if paused:
            pause_txt = big_font.render("PAUSED", True, (255, 255, 255))
            resume_txt = font.render("Press P to Resume", True, (200, 220, 255))
            canvas.blit(pause_txt, pause_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            canvas.blit(resume_txt, resume_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

    elif state == "gameover":
        over = big_font.render("GAME OVER", True, (255, 80, 80))
        final_sc = font.render(f"Final Score: {score}   |   Best: {high_score}", True, (255, 255, 255))
        restart = font.render("Press R to Play Again", True, (255, 215, 0))
        canvas.blit(over, over.get_rect(center=(WIDTH // 2, 210)))
        canvas.blit(final_sc, final_sc.get_rect(center=(WIDTH // 2, 290)))
        canvas.blit(restart, restart.get_rect(center=(WIDTH // 2, 370)))

    # Screen shake effect
    if shake_timer > 0:
        ox = random.randint(-6, 6)
        oy = random.randint(-6, 6)
        shake_timer -= 1
        screen.fill((40, 10, 15))
        screen.blit(canvas, (ox, oy))
    else:
        screen.blit(canvas, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()