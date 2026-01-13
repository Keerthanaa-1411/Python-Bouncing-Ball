import pygame
import random
import os
import json
pygame.init()
pygame.mixer.init()
correct_sound = pygame.mixer.Sound(r"C:\Users\charvi parmar\Downloads\correct.mp3")
wrong_sound = pygame.mixer.Sound(r"C:\Users\charvi parmar\Downloads\wrong.mp3")
game_over_sound = pygame.mixer.Sound(r"C:\Users\charvi parmar\Downloads\gameover.wav")
menu_select_sound = pygame.mixer.Sound(r"C:\Users\charvi parmar\Downloads\menuselect.mp3")
milestone_sound = pygame.mixer.Sound(r"C:\Users\charvi parmar\Downloads\awesome.mp3")

WIDTH, HEIGHT = 1540, 800
UI_PANEL_WIDTH = 340
GAME_AREA_WIDTH = 1200
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BOUNCING BALL")
main_menu_background = pygame.image.load(r"C:\Users\charvi parmar\Downloads\Main menu logo.jpg")
main_menu_background = pygame.transform.scale(main_menu_background, (WIDTH, HEIGHT))
game_background = pygame.image.load(r"C:\Users\charvi parmar\Downloads\Main game background.png").convert()
game_background = pygame.transform.scale(game_background, (WIDTH, HEIGHT))
gameover_background = pygame.image.load(r"C:\Users\charvi parmar\Downloads\gameover.png").convert()
gameover_background = pygame.transform.scale(gameover_background, (WIDTH, HEIGHT))
login_background = pygame.image.load(r"C:\Users\charvi parmar\Downloads\login page.jpg")
login_background = pygame.transform.scale(login_background, (WIDTH, HEIGHT))
instructions = pygame.image.load(r"C:\Users\charvi parmar\Downloads\insructions.png")
instructions = pygame.transform.scale(instructions, (WIDTH, HEIGHT))
leaderboard_bg = pygame.image.load(r"C:\Users\charvi parmar\Downloads\leaderboard.png")
leaderboard_bg = pygame.transform.scale(leaderboard_bg, (WIDTH, HEIGHT))
heart_full = pygame.image.load(r"C:\Users\charvi parmar\Downloads\heart_image.jpg")
heart_empty = pygame.image.load(r"C:\Users\charvi parmar\Downloads\grey_heart_image.jpeg")
heart_full = pygame.transform.scale(heart_full, (30, 30))
heart_empty = pygame.transform.scale(heart_empty, (30, 30))
font = pygame.font.SysFont(None, 48)
big_font = pygame.font.SysFont(None, 96)
COLORS = {"red": (255, 0, 0), "blue": (0, 0, 255), "green": (0, 255, 0), "yellow": (255, 255, 0)}
color_names = list(COLORS.keys())
ball_radius = 30
obstacles = []
OBSTACLE_WIDTH = 75
OBSTACLE_HEIGHT = 10
FIXED_OBSTACLES = [
    (UI_PANEL_WIDTH + 150, 250),
    (UI_PANEL_WIDTH + 650, 400),
    (UI_PANEL_WIDTH + 1050, 350)
]

def reset_ball():
    color_name = random.choice(color_names)
    return {
        "x": random.randint(UI_PANEL_WIDTH + ball_radius, UI_PANEL_WIDTH + GAME_AREA_WIDTH - ball_radius),
        "y": -ball_radius,
        "color": COLORS[color_name],
        "name": color_name
    }

def create_bins():
    bins = []
    bin_count = len(color_names)
    available_width = GAME_AREA_WIDTH - 20  # Add margin
    bin_width = available_width // bin_count
    start_x = UI_PANEL_WIDTH + 10  # Add padding from the left edge

    for i, color in enumerate(color_names):
        x_pos = start_x + i * bin_width + bin_width // 2
        bins.append({
            "x": x_pos,
            "y": HEIGHT - 100,
            "color": COLORS[color],
            "name": color
        })
    return bins

bins = create_bins()
clock = pygame.time.Clock()
last_milestone = 0
player_name = ""
in_login_screen = True
in_main_menu = True
paused = False
game_over = False
running = True
score = 0
wrong_drops = 0
max_wrong = 3
ball_speed_y = 3
speed_milestone = 0
balls = []
current_ball_index = 0
leaderboard_file = "leaderboard.json"
leaderboard = {}
if os.path.exists(leaderboard_file):
    with open(leaderboard_file, "r") as f:
        leaderboard = json.load(f)

def save_high_score():
    leaderboard[player_name] = max(score, leaderboard.get(player_name, 0))
    with open(leaderboard_file, "w") as f:
        json.dump(leaderboard, f)

def draw_bins():
    bin_count = len(bins)
    bin_width = (GAME_AREA_WIDTH - 20) // bin_count
    bin_height = 90

    for bin in bins:
        rect = pygame.Rect(bin["x"] - bin_width // 2, bin["y"] - bin_height // 2, bin_width - 5, bin_height)
        pygame.draw.rect(screen, bin["color"], rect, border_radius=15)

        # Gloss effect
        gloss_rect = pygame.Rect(rect.x, rect.y, bin_width - 5, bin_height // 4)
        pygame.draw.rect(screen, (255, 255, 255, 80), gloss_rect, border_radius=20)

        # Outline
        pygame.draw.rect(screen, (0, 0, 0), rect, 2, border_radius=15)

def show_game_over():
    screen.blit(gameover_background, (0, 0))
    final_score = font.render(f"Score: {score}", True, (0, 0, 0))
    high_score_text = font.render(f"High Score: {leaderboard[player_name]}", True, (0, 0, 0))
    restart_text_surf = font.render("Restart", True, (255, 255, 255))
    quit_text_surf = font.render("Quit", True, (255, 255, 255))
    leaderboard_text_surf = font.render("Leaderboard", True, (255, 255, 255))
    quit_width = 150
    screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + 50))
    screen.blit(high_score_text, (WIDTH // 2 - high_score_text.get_width() // 2, HEIGHT // 2 + 90))
    restart_rect = pygame.Rect(WIDTH // 2 - 150 // 2, HEIGHT // 2 + 140, 150, 40)
    leaderboard_rect = pygame.Rect(WIDTH // 2 - 260 // 2, 640, 280, 40)
    quit_rect = pygame.Rect(WIDTH // 2 - quit_width // 2, 590, quit_width, 40)
    pygame.draw.rect(screen, (100, 100, 100), quit_rect, border_radius=10)
    pygame.draw.rect(screen, (100, 100, 100), restart_rect, border_radius=10)
    pygame.draw.rect(screen, (100, 100, 100), leaderboard_rect, border_radius=10)
    screen.blit(quit_text_surf, (quit_rect.centerx - quit_text_surf.get_width() // 2,
                             quit_rect.centery - quit_text_surf.get_height() // 2 ))
    screen.blit(restart_text_surf, (restart_rect.centerx - restart_text_surf.get_width() // 2,
                                restart_rect.centery - restart_text_surf.get_height() // 2))
    screen.blit(leaderboard_text_surf, (leaderboard_rect.centerx - leaderboard_text_surf.get_width() // 2 + 10 ,
                                leaderboard_rect.centery - leaderboard_text_surf.get_height() // 2))

    pygame.display.flip()

    for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_rect.collidepoint(event.pos):
                    reset_game()
                elif quit_rect.collidepoint(event.pos):
                    return "quit"
                elif leaderboard_rect.collidepoint(event.pos):
                    show_leaderboard()    

def reset_game():
    global score, wrong_drops, ball_speed_y, speed_milestone, balls, game_over, COLORS, color_names, bins

    score = 0
    wrong_drops = 0
    speed_milestone = 0
    balls = [reset_ball()]
    game_over = False

    # Level-based logic
    if current_level == "easy":
        ball_speed_y = 4
        COLORS = {
            "red": (255, 0, 0),
            "blue": (0, 0, 255),
            "green": (0, 255, 0),
            "yellow": (255, 255, 0)
        }
    elif current_level == "medium":
        ball_speed_y = 4
        COLORS = {
            "red": (255, 0, 0),
            "blue": (0, 0, 255),
            "green": (0, 255, 0),
            "yellow": (255, 255, 0),
            "purple": (128, 0, 128),
            "orange": (255, 165, 0),
            "cyan": (0, 255, 255)
        }
    elif current_level == "hard":
        ball_speed_y = 4
        COLORS = {
            "red": (255, 0, 0),
            "blue": (0, 0, 255),
            "green": (0, 255, 0),
            "yellow": (255, 255, 0)
        }
        obstacles.clear()
        for pos in FIXED_OBSTACLES:
            obstacle_rect = pygame.Rect(pos[0], pos[1], OBSTACLE_WIDTH, OBSTACLE_HEIGHT)
            obstacles.append(obstacle_rect)

    color_names = list(COLORS.keys())
    bins = create_bins()  # 🔁 Recreate bins after updating COLORS and color_names


def show_login_screen():
    global player_name, in_login_screen
    typing = True
    input_box = pygame.Rect(WIDTH//2 - 150, HEIGHT//2, 300, 50)
    color_inactive = pygame.Color('black')
    color_active = pygame.Color('white')
    color = color_inactive
    active = False

    while typing:
        screen.blit(login_background, (0, 0))
        title = font.render("Welcome to Bouncing Ball", True, (0, 0, 0))
        prompt = font.render("Enter Your Name and Press Enter", True, (0, 0, 0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 120))
        screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT//2 - 60))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if input_box.collidepoint(event.pos):
                    active = True
                else:
                    active = False
                color = color_active if active else color_inactive
            elif event.type == pygame.KEYDOWN and active:
                if event.key == pygame.K_RETURN and player_name.strip():
                    if player_name not in leaderboard:
                        leaderboard[player_name] = 0
                        with open(leaderboard_file, "w") as f:
                            json.dump(leaderboard, f)
                    typing = False
                    in_login_screen = False
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                elif len(player_name) < 15:
                    player_name += event.unicode
        pygame.draw.rect(screen, color, input_box, 2)
        name_surface = font.render(player_name, True, (0, 0, 0))
        screen.blit(name_surface, (input_box.x + 10, input_box.y + 10))

        pygame.display.flip()
        clock.tick(30)

def show_main_menu():
    menu_running = True
    while menu_running:
        screen.blit(main_menu_background, (0, 0))
        font = pygame.font.Font(None, 36)
        start_text_surf = font.render("Start", True, (255, 255, 255))
        leaderboard_text_surf = font.render("Leaderboard", True, (255, 255, 255))
        instructions_text_surf = font.render("Instructions", True, (255, 255, 255))
        quit_text_surf = font.render("Quit", True, (255, 255, 255))
        start_width = 150
        instructions_width = 200
        leaderboard_width = 200
        quit_width = 150
        start_rect = pygame.Rect(WIDTH // 2 - start_width // 2, 460, start_width, 40)
        instructions_rect = pygame.Rect(WIDTH // 2 - instructions_width // 2, 520, instructions_width, 40)
        leaderboard_rect = pygame.Rect(WIDTH // 2 - leaderboard_width // 2, 580, leaderboard_width, 40)
        quit_rect = pygame.Rect(WIDTH // 2 - quit_width // 2, 640, quit_width, 40)
        pygame.draw.rect(screen, (0, 0, 0), start_rect, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), instructions_rect, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), leaderboard_rect, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), quit_rect, border_radius=10)
        screen.blit(start_text_surf, (start_rect.centerx - start_text_surf.get_width() // 2,
                              start_rect.centery - start_text_surf.get_height() // 2))
        screen.blit(instructions_text_surf, (instructions_rect.centerx - instructions_text_surf.get_width() // 2,
                                     instructions_rect.centery - instructions_text_surf.get_height() // 2))
        screen.blit(leaderboard_text_surf, (leaderboard_rect.centerx - leaderboard_text_surf.get_width() // 2,
                                     leaderboard_rect.centery - leaderboard_text_surf.get_height() // 2))
        screen.blit(quit_text_surf, (quit_rect.centerx - quit_text_surf.get_width() // 2,
                             quit_rect.centery - quit_text_surf.get_height() // 2))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_rect.collidepoint(event.pos):
                    return "start"
                elif instructions_rect.collidepoint(event.pos):
                    show_instructions()
                elif leaderboard_rect.collidepoint(event.pos):
                    show_leaderboard()  
                elif quit_rect.collidepoint(event.pos):
                    return "quit"

def show_instructions():
    screen.blit(instructions, (0, 0))
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                waiting = False

def show_leaderboard():
    screen.blit(leaderboard_bg, (0, 0))  # Draw your custom background

    text_font = pygame.font.SysFont(None, 40)

    sorted_scores = sorted(leaderboard.items(), key=lambda x: x[1], reverse=True)

    y = 160  # Adjust as needed to fit your background layout
    for rank, (name, score) in enumerate(sorted_scores[:10], 1):
        name_text = text_font.render(f"{rank}. {name}", True, (0, 0, 0))
        score_text = text_font.render(f"{score}", True, (0, 0, 0))

        screen.blit(name_text, (WIDTH // 2 - 300, y))
        screen.blit(score_text, (WIDTH // 2 + 130, y))
        y += 45

    pygame.display.flip()

    # Wait for any key to return
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                waiting = False

def show_level_selection():
    global current_level
    selecting = True
    while selecting:
        screen.fill((20, 20, 60))
        title = big_font.render("Select Difficulty Level", True, (255, 255, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))

        # Buttons
        easy_text = font.render("Easy", True, (0, 0, 0))
        medium_text = font.render("Medium", True, (0, 0, 0))
        hard_text = font.render("Hard", True, (0, 0, 0))

        easy_rect = pygame.Rect(WIDTH // 2 - 100, 250, 200, 50)
        medium_rect = pygame.Rect(WIDTH // 2 - 100, 350, 200, 50)
        hard_rect = pygame.Rect(WIDTH // 2 - 100, 450, 200, 50)

        pygame.draw.rect(screen, (144, 238, 144), easy_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 215, 0), medium_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 99, 71), hard_rect, border_radius=10)

        screen.blit(easy_text, (easy_rect.centerx - easy_text.get_width() // 2, easy_rect.centery - easy_text.get_height() // 2))
        screen.blit(medium_text, (medium_rect.centerx - medium_text.get_width() // 2, medium_rect.centery - medium_text.get_height() // 2))
        screen.blit(hard_text, (hard_rect.centerx - hard_text.get_width() // 2, hard_rect.centery - hard_text.get_height() // 2))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if easy_rect.collidepoint(event.pos):
                    current_level = "easy"
                    selecting = False
                elif medium_rect.collidepoint(event.pos):
                    current_level = "medium"
                    selecting = False
                elif hard_rect.collidepoint(event.pos):
                    current_level = "hard"
                    selecting = False

if in_login_screen:
    show_login_screen()
    show_level_selection()

def run_game():
    global running, paused, game_over, balls, current_ball_index, ball_speed_y, score, speed_milestone, max_wrong, wrong_drops, current_level, obstacles, last_milestone
    running = True
    in_main_menu = True
    game_over = True
    bins_shuffled = False
    reset_game()
    while running:
        if in_main_menu:
            choice = show_main_menu()
            if choice == "start":
                menu_select_sound.play()
                in_main_menu = False
                reset_game()
            elif choice == "quit":
                pygame.quit()
                quit() 
        if game_over:
            choice = show_game_over()
            if choice == "quit":
                save_high_score()
                pygame.quit()
                quit()                           
        screen.blit(game_background, (0, 0))
        if current_level == "hard":
            for obs in obstacles:
                pygame.draw.rect(screen, (100, 0, 0), obs)
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(50)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_high_score()
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if pause_button.collidepoint(event.pos):
                    paused = not paused
                elif restart_button.collidepoint(event.pos):
                    reset_game()
            elif event.type == pygame.KEYDOWN:
                if in_main_menu and event.key == pygame.K_SPACE:
                    menu_select_sound.play()
                    in_main_menu = False
                    reset_game()
                elif event.key == pygame.K_ESCAPE:
                    confirm_quit = True
                    while confirm_quit:
                        screen.fill((0, 0, 0))
                        quit_msg = font.render("Are you sure you want to quit? (Y/N)", True, (255, 255, 255))
                        screen.blit(quit_msg, (WIDTH // 2 - quit_msg.get_width() // 2, HEIGHT // 2))
                        pygame.display.flip()
                        for quit_event in pygame.event.get():
                            if quit_event.type == pygame.QUIT:
                                confirm_quit = False
                                running = False
                            elif quit_event.type == pygame.KEYDOWN:
                                if quit_event.key == pygame.K_y:
                                    running = False
                                    confirm_quit = False    
                                elif quit_event.key == pygame.K_n:
                                    for i in range(3, 0, -1):
                                        screen.blit(game_background, (0, 0))
                                        for ball in balls:
                                            pygame.draw.circle(screen, ball["color"], (ball["x"], ball["y"]), ball_radius)
                                        draw_bins()
                                        panel_rect = pygame.Rect(0, 0, UI_PANEL_WIDTH, HEIGHT)
                                        pygame.draw.rect(screen, (40, 40, 60), panel_rect)

                                        score_text = font.render(f"Score: {score}", True, (255, 255, 255))
                                        screen.blit(score_text, (20, 20))

                                        high_score_text = font.render(f"High Score: {leaderboard.get(player_name, 0)}", True, (255, 255, 255))
                                        screen.blit(high_score_text, (20, 60))

                                        for i in range(max_wrong):
                                            heart_x = 20 + i * 35  # spacing between hearts
                                            heart_y = 100
                                            if i < (max_wrong - wrong_drops):
                                                screen.blit(heart_full, (heart_x, heart_y))
                                            else:
                                                screen.blit(heart_empty, (heart_x, heart_y))
                                        countdown_text = big_font.render(str(i), True, (0, 0, 255))
                                        screen.blit(countdown_text, (WIDTH // 2 - countdown_text.get_width() // 2, HEIGHT // 2))
                                        pygame.display.flip()
                                        pygame.time.delay(1000)
                                        confirm_quit = False
                elif game_over and event.key == pygame.K_SPACE:
                    reset_game()
                elif not paused and event.key == pygame.K_p:
                    paused = True
                elif paused and event.key == pygame.K_r:
                    paused = False
                    for i in range(3, 0, -1):
                        screen.blit(game_background, (0, 0))
                        for ball in balls:
                            pygame.draw.circle(screen, ball["color"], (ball["x"], ball["y"]), ball_radius)
                        draw_bins()
                        panel_rect = pygame.Rect(0, 0, UI_PANEL_WIDTH, HEIGHT)
                        pygame.draw.rect(screen, (40, 40, 60), panel_rect)
                        score_text = font.render(f"Score: {score}", True, (255, 255, 255))
                        screen.blit(score_text, (20, 20))
                        high_score_text = font.render(f"High Score: {leaderboard.get(player_name, 0)}", True, (255, 255, 255))
                        screen.blit(high_score_text, (20, 60))
                        for i in range(max_wrong):
                            heart_x = 20 + i * 35  # spacing between hearts
                            heart_y = 100
                            if i < (max_wrong - wrong_drops):
                                screen.blit(heart_full, (heart_x, heart_y))
                            else:
                                screen.blit(heart_empty, (heart_x, heart_y))
                        countdown_text = big_font.render(str(i), True, (0, 0, 255))
                        screen.blit(countdown_text, (WIDTH // 2 - countdown_text.get_width() // 2, HEIGHT // 2))
                        pygame.display.flip()
                        pygame.time.delay(1000)
                        paused = False

        if in_main_menu:
            show_main_menu()
        elif game_over:
            save_high_score()
            show_game_over()
            pygame.display.flip()
        elif paused:
            pause_text = big_font.render("Paused", True, (255, 255, 255))
            screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2))
            pygame.display.flip()
        else:
            if keys[pygame.K_LEFT]:
                balls[current_ball_index]["x"] = max(UI_PANEL_WIDTH + ball_radius, balls[current_ball_index]["x"] - 12)
            if keys[pygame.K_RIGHT]:
                balls[current_ball_index]["x"] = min(UI_PANEL_WIDTH + GAME_AREA_WIDTH - ball_radius, balls[current_ball_index]["x"] + 12)

            pygame.draw.line(screen, (255, 0, 0), (UI_PANEL_WIDTH, 0), (UI_PANEL_WIDTH, HEIGHT), 2)
            bin_width = GAME_AREA_WIDTH // len(color_names)

            new_balls = []
            for ball in balls:
                ball["y"] += ball_speed_y

    # Draw ball and shadow
                shadow = pygame.Surface((40, 40), pygame.SRCALPHA)
                pygame.draw.circle(shadow, (*ball["color"], 60), (20, 20), 20)
                screen.blit(shadow, (ball["x"] - 20, ball["y"] - 20))
                pygame.draw.circle(screen, (0, 0, 0), (ball["x"], ball["y"]), ball_radius + 2)
                pygame.draw.circle(screen, ball["color"], (ball["x"], ball["y"]), ball_radius)

                ball_rect = pygame.Rect(ball["x"] - ball_radius, ball["y"] - ball_radius, ball_radius * 2, ball_radius * 2)

    # ✅ Check obstacle collision during fall
                obstacle_hit = False
                if current_level == "hard":
                    for obs in obstacles:
                        if ball_rect.colliderect(obs):
                            wrong_drops += 1
                            wrong_sound.play()
                            if wrong_drops >= max_wrong:
                                game_over = True
                                game_over_sound.play()
                            else:
                                new_balls.append(reset_ball())
                            obstacle_hit = True
                            break  # No need to check further

                if obstacle_hit:
                    continue  # Don't process bin check or further logic

    # ✅ If reached bottom, check for bin match
                if ball["y"] + ball_radius >= HEIGHT - 100:
                    matched = False
                    for i, color in enumerate(color_names):
                        bin_x = UI_PANEL_WIDTH + i * bin_width + bin_width // 2
                        if bin_x - 100 < ball["x"] < bin_x + 100 and ball["name"] == color:
                            matched = True
                            score += 1
                            correct_sound.play()
                            if score % 10 == 0 and score != 0 and score != last_milestone:
                                milestone_sound.play()
                                last_milestone = score
    
                            break
                    if not matched:
                        wrong_drops += 1
                        wrong_sound.play()
                    if wrong_drops >= max_wrong:
                        game_over = True
                        game_over_sound.play()
                    else:
                        new_balls.append(reset_ball())
                else:
                    new_balls.append(ball)

            balls = new_balls


            if score // 10 > speed_milestone:
                ball_speed_y += 1
                speed_milestone = score // 10

            draw_bins()
            panel_rect = pygame.Rect(0, 0, UI_PANEL_WIDTH, HEIGHT)
            pygame.draw.rect(screen, (40, 40, 60), panel_rect)

            score_text = font.render(f"Score: {score}", True, (255, 255, 255))
            screen.blit(score_text, (20, 20))

            high_score_text = font.render(f"High Score: {leaderboard.get(player_name, 0)}", True, (255, 255, 255))
            screen.blit(high_score_text, (20, 60))

            for i in range(max_wrong):
                heart_x = 20 + i * 35  # spacing between hearts
                heart_y = 100
                if i < (max_wrong - wrong_drops):
                    screen.blit(heart_full, (heart_x, heart_y))
                else:
                    screen.blit(heart_empty, (heart_x, heart_y))
            pause_button = pygame.Rect(50, 200, 150, 40)
            restart_button = pygame.Rect(50, 260, 150, 40)

            pygame.draw.rect(screen, (100, 100, 100), pause_button, border_radius=10)
            pygame.draw.rect(screen, (100, 100, 100), restart_button, border_radius=10)

            pause_text = font.render("Pause", True, (255, 255, 255))
            restart_text = font.render("Restart", True, (255, 255, 255))

            screen.blit(pause_text, (pause_button.centerx - pause_text.get_width() // 2,
                        pause_button.centery - pause_text.get_height() // 2))

            screen.blit(restart_text, (restart_button.centerx - restart_text.get_width() // 2,
                        restart_button.centery - restart_text.get_height() // 2))
            pygame.display.update()
            clock.tick(60)
if __name__ == "__main__":
    run_game()
pygame.quit()