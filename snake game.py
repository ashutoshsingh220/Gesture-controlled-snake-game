import os
import random

import pygame

from gesture_controller import GestureController


pygame.mixer.init()
pygame.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resource_path(folder, filename):
    return os.path.join(BASE_DIR, folder, filename)


SCREEN_WIDTH = 540
SCREEN_HEIGHT = 960
BOARD_WIDTH = 360
BOARD_HEIGHT = 624
BOARD_X = (SCREEN_WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 184

white = (255, 255, 255)
black = (8, 12, 10)
forest_dark = (10, 26, 18)
forest_mid = (22, 51, 32)
forest_light = (66, 112, 61)
panel_dark = (17, 26, 21)
panel_mid = (38, 52, 38)
panel_edge = (118, 96, 58)
stone_light = (110, 123, 96)
stone_dark = (46, 56, 44)
gold = (226, 196, 112)
apple_red = (214, 44, 43)
apple_shine = (255, 124, 115)
leaf_green = (87, 179, 61)
snake_light = (129, 226, 58)
snake_mid = (73, 173, 33)
snake_dark = (34, 92, 20)
ui_green = (112, 202, 46)
ui_green_dark = (59, 114, 28)
ui_brown = (144, 104, 46)
ui_brown_dark = (91, 60, 25)
danger_red = (210, 57, 50)
danger_dark = (112, 24, 20)

gameWindow = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snaky Snaky")

clock = pygame.time.Clock()
title_font = pygame.font.SysFont("Impact", 78)
subtitle_font = pygame.font.SysFont("Impact", 34)
menu_font = pygame.font.SysFont("Impact", 32)
hud_font = pygame.font.SysFont("Impact", 24)
number_font = pygame.font.SysFont("Impact", 40)
body_font = pygame.font.SysFont("Segoe UI Semibold", 22)
small_font = pygame.font.SysFont("Segoe UI", 18)

HOME = "HOME"
PLAYING = "PLAYING"
GAME_OVER = "GAME_OVER"
OVERLAY_NONE = "NONE"
OVERLAY_HIGHSCORES = "HIGHSCORES"
OVERLAY_SETTINGS = "SETTINGS"


def load_music(filename):
    pygame.mixer.music.load(resource_path("music", filename))
    pygame.mixer.music.play(100)
    pygame.mixer.music.set_volume(0.6)


load_music("wc.mp3")


def draw_vertical_gradient(surface, top_color, bottom_color):
    for y in range(SCREEN_HEIGHT):
        ratio = y / max(SCREEN_HEIGHT - 1, 1)
        color = (
            int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio),
            int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio),
            int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio),
        )
        pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))


def draw_jungle_background(surface, darker=False):
    top = (18, 46, 30) if darker else (37, 88, 61)
    bottom = (8, 18, 14) if darker else (16, 38, 24)
    draw_vertical_gradient(surface, top, bottom)

    for i in range(7):
        color = (18, 44 + i * 8, 24)
        pygame.draw.ellipse(surface, color, (-80 + i * 14, 70 + i * 110, 220, 120))
        pygame.draw.ellipse(surface, color, (SCREEN_WIDTH - 120 - i * 18, 20 + i * 125, 240, 140))

    for x in (0, SCREEN_WIDTH - 30):
        pygame.draw.rect(surface, (16, 32, 19), (x, 0, 30, SCREEN_HEIGHT))

    for anchor_x in (20, SCREEN_WIDTH - 20, 110, SCREEN_WIDTH - 110):
        pygame.draw.line(surface, (24, 55, 31), (anchor_x, 0), (anchor_x - 20, 220), 7)
        pygame.draw.line(surface, (24, 55, 31), (anchor_x, 0), (anchor_x + 26, 170), 5)

    for leaf_x, leaf_y in ((32, 112), (66, 166), (470, 136), (442, 220), (70, 828), (456, 810)):
        pygame.draw.ellipse(surface, (32, 108, 44), (leaf_x, leaf_y, 54, 24))
        pygame.draw.ellipse(surface, (18, 72, 31), (leaf_x + 8, leaf_y + 6, 42, 16))

    pygame.draw.ellipse(surface, (255, 255, 255, 0), (0, 0, 0, 0))


def draw_shadowed_text(surface, text, font, color, shadow_color, center):
    shadow = font.render(text, True, shadow_color)
    rect = shadow.get_rect(center=(center[0] + 4, center[1] + 4))
    surface.blit(shadow, rect)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    surface.blit(rendered, rect)
    return rect


def draw_leaf_pair(surface, rect):
    left_leaf = pygame.Rect(rect.left - 18, rect.centery - 8, 24, 18)
    right_leaf = pygame.Rect(rect.right - 6, rect.centery - 8, 24, 18)
    pygame.draw.ellipse(surface, (83, 155, 53), left_leaf)
    pygame.draw.ellipse(surface, (53, 116, 36), left_leaf.inflate(-6, -6))
    pygame.draw.ellipse(surface, (83, 155, 53), right_leaf)
    pygame.draw.ellipse(surface, (53, 116, 36), right_leaf.inflate(-6, -6))


def draw_button(surface, rect, label, primary=True, active=True):
    shadow_rect = rect.move(0, 8)
    pygame.draw.rect(surface, (16, 20, 15), shadow_rect, border_radius=16)
    outer = ui_green if primary else ui_brown
    inner = ui_green_dark if primary else ui_brown_dark
    edge = gold if primary else (198, 164, 103)
    if not active:
        outer = tuple(max(channel - 50, 20) for channel in outer)
        inner = tuple(max(channel - 40, 20) for channel in inner)
    pygame.draw.rect(surface, outer, rect, border_radius=16)
    pygame.draw.rect(surface, inner, rect.inflate(-10, -10), border_radius=12)
    pygame.draw.rect(surface, edge, rect, width=3, border_radius=16)
    draw_leaf_pair(surface, rect)
    draw_shadowed_text(surface, label, menu_font, white, black, rect.center)
    return rect


def draw_panel(surface, rect, title=None):
    pygame.draw.rect(surface, (12, 16, 15), rect.inflate(8, 12), border_radius=26)
    pygame.draw.rect(surface, panel_dark, rect, border_radius=22)
    pygame.draw.rect(surface, panel_mid, rect.inflate(-12, -12), border_radius=18)
    pygame.draw.rect(surface, panel_edge, rect, width=3, border_radius=22)
    if title:
        draw_shadowed_text(surface, title, hud_font, gold, black, (rect.centerx, rect.top + 24))


def draw_stat_box(surface, rect, label, value):
    draw_panel(surface, rect)
    draw_shadowed_text(surface, label, hud_font, gold, black, (rect.centerx, rect.top + 24))
    draw_shadowed_text(surface, str(value), number_font, white, black, (rect.centerx, rect.centery + 10))


def draw_pause_button(surface, rect, paused):
    draw_button(surface, rect, "PLAY" if paused else "II", primary=True)


def draw_board_frame(surface, board_rect):
    outer = board_rect.inflate(36, 36)
    pygame.draw.rect(surface, stone_dark, outer, border_radius=22)
    pygame.draw.rect(surface, stone_light, outer, width=6, border_radius=22)
    inner = board_rect.inflate(10, 10)
    pygame.draw.rect(surface, forest_dark, inner, border_radius=10)
    pygame.draw.rect(surface, (18, 42, 23), board_rect)
    pygame.draw.rect(surface, (48, 84, 52), board_rect, width=2)

    cell = 24
    for x in range(board_rect.left, board_rect.right + 1, cell):
        pygame.draw.line(surface, (28, 63, 35), (x, board_rect.top), (x, board_rect.bottom), 1)
    for y in range(board_rect.top, board_rect.bottom + 1, cell):
        pygame.draw.line(surface, (28, 63, 35), (board_rect.left, y), (board_rect.right, y), 1)


def draw_food(surface, board_rect, x, y, size):
    center_x = board_rect.left + x + size // 2
    center_y = board_rect.top + y + size // 2
    radius = size // 2
    pygame.draw.circle(surface, apple_red, (center_x, center_y), radius)
    pygame.draw.circle(surface, apple_shine, (center_x - 6, center_y - 6), max(4, radius // 3))
    pygame.draw.line(surface, (89, 57, 19), (center_x, center_y - radius + 2), (center_x + 2, center_y - radius - 11), 3)
    pygame.draw.ellipse(surface, leaf_green, (center_x + 3, center_y - radius - 10, 16, 9))


def draw_snake(surface, board_rect, snk_list, snake_size, velocity_x, velocity_y):
    radius = snake_size // 2
    for index, (x, y) in enumerate(snk_list):
        center = (board_rect.left + x + radius, board_rect.top + y + radius)
        body_color = snake_light if index == len(snk_list) - 1 else snake_mid
        pygame.draw.circle(surface, body_color, center, radius + (1 if index == len(snk_list) - 1 else 0))
        pygame.draw.circle(surface, snake_dark, center, radius, 2)

        if index == len(snk_list) - 1:
            if velocity_x > 0:
                eye1 = (center[0] + 7, center[1] - 6)
                eye2 = (center[0] + 7, center[1] + 6)
                tongue = [(center[0] + 14, center[1]), (center[0] + 22, center[1] - 3), (center[0] + 22, center[1] + 3)]
            elif velocity_x < 0:
                eye1 = (center[0] - 7, center[1] - 6)
                eye2 = (center[0] - 7, center[1] + 6)
                tongue = [(center[0] - 14, center[1]), (center[0] - 22, center[1] - 3), (center[0] - 22, center[1] + 3)]
            elif velocity_y < 0:
                eye1 = (center[0] - 6, center[1] - 7)
                eye2 = (center[0] + 6, center[1] - 7)
                tongue = [(center[0], center[1] - 14), (center[0] - 3, center[1] - 22), (center[0] + 3, center[1] - 22)]
            else:
                eye1 = (center[0] - 6, center[1] + 7)
                eye2 = (center[0] + 6, center[1] + 7)
                tongue = [(center[0], center[1] + 14), (center[0] - 3, center[1] + 22), (center[0] + 3, center[1] + 22)]

            pygame.draw.circle(surface, white, eye1, 4)
            pygame.draw.circle(surface, white, eye2, 4)
            pygame.draw.circle(surface, black, eye1, 2)
            pygame.draw.circle(surface, black, eye2, 2)
            pygame.draw.polygon(surface, danger_red, tongue)


def spawn_food(game_state):
    while True:
        food_x = random.randrange(0, BOARD_WIDTH - game_state["snake_size"], game_state["snake_size"])
        food_y = random.randrange(0, BOARD_HEIGHT - game_state["snake_size"], game_state["snake_size"])
        if [food_x, food_y] not in game_state["snk_list"]:
            return food_x, food_y


def initialize_game_state():
    highscore_path = os.path.join(BASE_DIR, "highscore.txt")
    if not os.path.exists(highscore_path):
        with open(highscore_path, "w", encoding="utf-8") as file:
            file.write("0")

    with open(highscore_path, "r", encoding="utf-8") as file:
        highscore = file.read().strip() or "0"

    snake_size = 24
    start_x = (BOARD_WIDTH // 2 // snake_size) * snake_size
    start_y = (BOARD_HEIGHT // 2 // snake_size) * snake_size
    food_x = random.randrange(0, BOARD_WIDTH - snake_size, snake_size)
    food_y = random.randrange(0, BOARD_HEIGHT - snake_size, snake_size)
    return {
        "snake_x": start_x,
        "snake_y": start_y,
        "velocity_x": 0,
        "velocity_y": 0,
        "snk_list": [],
        "snk_length": 1,
        "score": 0,
        "init_velocity": snake_size,
        "snake_size": snake_size,
        "fps": 5,
        "base_fps": 5,
        "max_fps": 14,
        "food_x": food_x,
        "food_y": food_y,
        "highscore_path": highscore_path,
        "highscore": highscore,
        "paused": False,
        "current_direction": None,
    }


def apply_direction(game_state, direction_name):
    init_velocity = game_state["init_velocity"]
    velocity_x = game_state["velocity_x"]
    velocity_y = game_state["velocity_y"]

    if direction_name == "RIGHT" and velocity_x == 0:
        game_state["velocity_x"] = init_velocity
        game_state["velocity_y"] = 0
        game_state["current_direction"] = "RIGHT"
    elif direction_name == "LEFT" and velocity_x == 0:
        game_state["velocity_x"] = -init_velocity
        game_state["velocity_y"] = 0
        game_state["current_direction"] = "LEFT"
    elif direction_name == "UP" and velocity_y == 0:
        game_state["velocity_y"] = -init_velocity
        game_state["velocity_x"] = 0
        game_state["current_direction"] = "UP"
    elif direction_name == "DOWN" and velocity_y == 0:
        game_state["velocity_y"] = init_velocity
        game_state["velocity_x"] = 0
        game_state["current_direction"] = "DOWN"


def handle_gesture(game_state, gesture):
    if gesture in {"LEFT", "RIGHT", "UP", "DOWN"}:
        apply_direction(game_state, gesture)


def update_gameplay(game_state):
    if game_state["paused"]:
        return None

    game_state["snake_x"] += game_state["velocity_x"]
    game_state["snake_y"] += game_state["velocity_y"]

    snake_x = game_state["snake_x"]
    snake_y = game_state["snake_y"]
    snake_size = game_state["snake_size"]

    if snake_x == game_state["food_x"] and snake_y == game_state["food_y"]:
        game_state["score"] += 10
        game_state["food_x"], game_state["food_y"] = spawn_food(game_state)
        game_state["snk_length"] += 3
        game_state["fps"] = min(game_state["base_fps"] + game_state["score"] // 60, game_state["max_fps"])
        if game_state["score"] > int(game_state["highscore"]):
            game_state["highscore"] = str(game_state["score"])

    head = [snake_x, snake_y]
    game_state["snk_list"].append(head)
    if len(game_state["snk_list"]) > game_state["snk_length"]:
        del game_state["snk_list"][0]

    if head in game_state["snk_list"][:-1]:
        load_music("bgm1.mp3")
        return GAME_OVER

    if snake_x < 0 or snake_x > BOARD_WIDTH - snake_size or snake_y < 0 or snake_y > BOARD_HEIGHT - snake_size:
        load_music("bgm2.mp3")
        return GAME_OVER

    return None


def save_highscore(game_state):
    with open(game_state["highscore_path"], "w", encoding="utf-8") as file:
        file.write(str(game_state["highscore"]))


def start_game():
    load_music("bgm.mp3")
    return initialize_game_state(), PLAYING, OVERLAY_NONE


def build_home_buttons():
    return {
        "play": pygame.Rect(130, 362, 280, 84),
        "highscores": pygame.Rect(145, 476, 250, 72),
        "settings": pygame.Rect(145, 572, 250, 72),
        "exit": pygame.Rect(160, 670, 220, 68),
    }


def build_game_over_buttons():
    return {
        "retry": pygame.Rect(130, 626, 280, 84),
        "menu": pygame.Rect(145, 732, 250, 72),
    }


def draw_logo(surface):
    draw_shadowed_text(surface, "SNAKE", title_font, snake_light, black, (SCREEN_WIDTH // 2, 164))
    pygame.draw.circle(surface, snake_light, (374, 162), 28)
    pygame.draw.circle(surface, white, (366, 154), 6)
    pygame.draw.circle(surface, white, (384, 154), 6)
    pygame.draw.circle(surface, black, (368, 156), 3)
    pygame.draw.circle(surface, black, (386, 156), 3)
    pygame.draw.polygon(surface, danger_red, [(374, 178), (365, 190), (374, 188), (383, 190)])


def draw_home_screen(surface, game_state, overlay_mode, ai_message):
    draw_jungle_background(surface)
    draw_logo(surface)

    buttons = build_home_buttons()
    draw_button(surface, buttons["play"], "PLAY", primary=True)
    draw_button(surface, buttons["highscores"], "HIGHSCORES", primary=False)
    draw_button(surface, buttons["settings"], "SETTINGS", primary=False)
    draw_button(surface, buttons["exit"], "EXIT", primary=False)

    tag_rect = pygame.Rect(84, 776, 372, 104)
    draw_panel(surface, tag_rect, "CONTROLS")
    draw_shadowed_text(surface, "Point your index finger to move", body_font, white, black, (tag_rect.centerx, tag_rect.top + 54))
    draw_shadowed_text(surface, ai_message, small_font, gold, black, (tag_rect.centerx, tag_rect.top + 84))

    if overlay_mode == OVERLAY_HIGHSCORES:
        popup = pygame.Rect(92, 308, 356, 236)
        draw_panel(surface, popup, "BEST SCORE")
        draw_shadowed_text(surface, str(game_state["highscore"]), title_font, snake_light, black, (popup.centerx, popup.centery + 6))
        draw_shadowed_text(surface, "Press H again to close", small_font, gold, black, (popup.centerx, popup.bottom - 32))
    elif overlay_mode == OVERLAY_SETTINGS:
        popup = pygame.Rect(72, 292, 396, 274)
        draw_panel(surface, popup, "SETTINGS")
        lines = [
            "ENTER: start game",
            "SPACE: pause during play",
            "Mouse: click menu buttons",
            "Gesture: point index finger to steer",
        ]
        for index, line in enumerate(lines):
            draw_shadowed_text(surface, line, body_font, white, black, (popup.centerx, popup.top + 72 + index * 42))
        draw_shadowed_text(surface, "Press S again to close", small_font, gold, black, (popup.centerx, popup.bottom - 28))


def draw_play_screen(surface, game_state, ai_message):
    draw_jungle_background(surface, darker=True)

    score_rect = pygame.Rect(42, 46, 130, 104)
    best_rect = pygame.Rect(SCREEN_WIDTH - 172, 46, 130, 104)
    pause_rect = pygame.Rect((SCREEN_WIDTH - 84) // 2, 58, 84, 80)
    board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT)

    draw_stat_box(surface, score_rect, "SCORE", game_state["score"])
    draw_stat_box(surface, best_rect, "BEST", game_state["highscore"])
    draw_pause_button(surface, pause_rect, game_state["paused"])
    draw_board_frame(surface, board_rect)
    draw_food(surface, board_rect, game_state["food_x"], game_state["food_y"], game_state["snake_size"])
    draw_snake(surface, board_rect, game_state["snk_list"], game_state["snake_size"], game_state["velocity_x"], game_state["velocity_y"])

    footer_rect = pygame.Rect(74, 842, 392, 72)
    draw_panel(surface, footer_rect)
    direction_label = game_state["current_direction"] or "WAITING"
    draw_shadowed_text(surface, f"CAMERA {direction_label}  |  {ai_message}", small_font, white, black, footer_rect.center)

    if game_state["paused"]:
        overlay = pygame.Rect(84, 410, 372, 162)
        draw_panel(surface, overlay, "PAUSED")
        draw_shadowed_text(surface, "Press SPACE or tap pause to continue", body_font, white, black, (overlay.centerx, overlay.centery))

    return {"pause": pause_rect}


def draw_game_over_screen(surface, game_state):
    draw_jungle_background(surface, darker=True)
    draw_shadowed_text(surface, "GAME", title_font, (228, 228, 228), black, (SCREEN_WIDTH // 2, 148))
    draw_shadowed_text(surface, "OVER", title_font, danger_red, black, (SCREEN_WIDTH // 2, 230))

    card = pygame.Rect(96, 300, 348, 292)
    draw_panel(surface, card)
    draw_shadowed_text(surface, "SCORE", hud_font, gold, black, (card.centerx, card.top + 68))
    draw_shadowed_text(surface, str(game_state["score"]), title_font, white, black, (card.centerx, card.top + 124))
    draw_shadowed_text(surface, "BEST SCORE", hud_font, gold, black, (card.centerx, card.top + 184))
    draw_shadowed_text(surface, str(game_state["highscore"]), subtitle_font, snake_light, black, (card.centerx, card.top + 230))

    buttons = build_game_over_buttons()
    draw_button(surface, buttons["retry"], "TRY AGAIN", primary=True)
    draw_button(surface, buttons["menu"], "MENU", primary=False)

    snake_center = (SCREEN_WIDTH // 2 - 30, 846)
    for offset in range(7):
        radius = 26 - offset * 2
        pygame.draw.circle(surface, snake_mid, (snake_center[0] + offset * 34, snake_center[1] + offset * 8), max(radius, 10))
        pygame.draw.circle(surface, snake_dark, (snake_center[0] + offset * 34, snake_center[1] + offset * 8), max(radius, 10), 2)
    pygame.draw.circle(surface, white, (snake_center[0] - 10, snake_center[1] - 8), 6)
    pygame.draw.circle(surface, white, (snake_center[0] + 10, snake_center[1] - 8), 6)
    pygame.draw.line(surface, black, (snake_center[0] - 12, snake_center[1] - 10), (snake_center[0] - 4, snake_center[1] - 2), 3)
    pygame.draw.line(surface, black, (snake_center[0] - 4, snake_center[1] - 10), (snake_center[0] - 12, snake_center[1] - 2), 3)
    pygame.draw.line(surface, black, (snake_center[0] + 8, snake_center[1] - 10), (snake_center[0] + 16, snake_center[1] - 2), 3)
    pygame.draw.line(surface, black, (snake_center[0] + 16, snake_center[1] - 10), (snake_center[0] + 8, snake_center[1] - 2), 3)
    pygame.draw.polygon(surface, danger_red, [(snake_center[0], snake_center[1] + 16), (snake_center[0] - 5, snake_center[1] + 29), (snake_center[0] + 5, snake_center[1] + 29)])
    return buttons


def main():
    game_state = initialize_game_state()
    controller = GestureController(show_window=True)
    game_mode = HOME
    overlay_mode = OVERLAY_NONE
    running = True
    home_buttons = build_home_buttons()
    game_over_buttons = build_game_over_buttons()

    while running:
        gesture_result = controller.process_frame()
        active_gesture = gesture_result["gesture"]
        ai_message = gesture_result["message"]
        if gesture_result["quit_requested"]:
            running = False

        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_mode == PLAYING:
                        game_state["paused"] = not game_state["paused"]
                    else:
                        running = False

                if game_mode == HOME:
                    if event.key == pygame.K_RETURN:
                        game_state, game_mode, overlay_mode = start_game()
                    elif event.key == pygame.K_h:
                        overlay_mode = OVERLAY_NONE if overlay_mode == OVERLAY_HIGHSCORES else OVERLAY_HIGHSCORES
                    elif event.key == pygame.K_s:
                        overlay_mode = OVERLAY_NONE if overlay_mode == OVERLAY_SETTINGS else OVERLAY_SETTINGS

                elif game_mode == PLAYING:
                    if event.key == pygame.K_SPACE:
                        game_state["paused"] = not game_state["paused"]
                    elif event.key == pygame.K_RIGHT:
                        apply_direction(game_state, "RIGHT")
                    elif event.key == pygame.K_LEFT:
                        apply_direction(game_state, "LEFT")
                    elif event.key == pygame.K_UP:
                        apply_direction(game_state, "UP")
                    elif event.key == pygame.K_DOWN:
                        apply_direction(game_state, "DOWN")

                elif game_mode == GAME_OVER:
                    if event.key == pygame.K_RETURN:
                        game_state, game_mode, overlay_mode = start_game()
                    elif event.key == pygame.K_m:
                        save_highscore(game_state)
                        load_music("wc.mp3")
                        game_mode = HOME
                        overlay_mode = OVERLAY_NONE

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_mode == HOME:
                    if home_buttons["play"].collidepoint(mouse_pos):
                        game_state, game_mode, overlay_mode = start_game()
                    elif home_buttons["highscores"].collidepoint(mouse_pos):
                        overlay_mode = OVERLAY_NONE if overlay_mode == OVERLAY_HIGHSCORES else OVERLAY_HIGHSCORES
                    elif home_buttons["settings"].collidepoint(mouse_pos):
                        overlay_mode = OVERLAY_NONE if overlay_mode == OVERLAY_SETTINGS else OVERLAY_SETTINGS
                    elif home_buttons["exit"].collidepoint(mouse_pos):
                        running = False

                elif game_mode == PLAYING:
                    pause_rect = pygame.Rect((SCREEN_WIDTH - 84) // 2, 58, 84, 80)
                    if pause_rect.collidepoint(mouse_pos):
                        game_state["paused"] = not game_state["paused"]

                elif game_mode == GAME_OVER:
                    if game_over_buttons["retry"].collidepoint(mouse_pos):
                        game_state, game_mode, overlay_mode = start_game()
                    elif game_over_buttons["menu"].collidepoint(mouse_pos):
                        save_highscore(game_state)
                        load_music("wc.mp3")
                        game_mode = HOME
                        overlay_mode = OVERLAY_NONE

        if game_mode == HOME:
            draw_home_screen(gameWindow, game_state, overlay_mode, ai_message)

        elif game_mode == PLAYING:
            if active_gesture:
                handle_gesture(game_state, active_gesture)
            next_mode = update_gameplay(game_state)
            if next_mode == GAME_OVER:
                save_highscore(game_state)
                game_mode = GAME_OVER
            draw_play_screen(gameWindow, game_state, ai_message)

        elif game_mode == GAME_OVER:
            draw_game_over_screen(gameWindow, game_state)

        pygame.display.update()
        clock.tick(game_state["fps"] if game_mode == PLAYING else 30)

    controller.close()
    pygame.quit()
    quit()


main()
