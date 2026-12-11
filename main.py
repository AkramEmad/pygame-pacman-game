import pygame
import sys
import os

# Import necessary classes
from Cruiser import Cruiser
from Direction import Direction
from Maze import Maze
from Planner import Planner
from Sniffer import Sniffer

from PacMan import PacMan
from Trickster import Trickster
from constants import FONT_COLOR, GAME_OVER, MOVE_EVENT, WINDOW_HEIGHT, WINDOW_WIDTH

# Initialize PyGame
pygame.init()

# Set the dimensions of the game screen
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Pac-Man Game')
font = pygame.font.Font(None, 24)  # Default font with size 24

# Colors for the menu
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = (0, 128, 255)
BUTTON_HOVER_COLOR = (0, 102, 204)

# Create a clock object to manage the frame rate
clock = pygame.time.Clock()


def draw_text(text, font, color, surface, x, y):
    """Helper function to draw text on the screen."""
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    text_rect.topleft = (x, y)
    surface.blit(text_obj, text_rect)


def main_menu():
    """Function to display the main menu and allow level selection."""
    menu_running = True
    selected_level = None
    while menu_running:
        screen.fill(BLACK)  # Clear the screen with black background

        # Get mouse position
        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()

        # Button positions
        level1_button_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 75, 300, 50)
        level2_button_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 25, 300, 50)

        # Draw Level 1 Button
        if level1_button_rect.collidepoint(mouse):
            pygame.draw.rect(screen, BUTTON_HOVER_COLOR, level1_button_rect)
            if click[0] == 1:  # Left mouse button clicked
                selected_level = 1
                menu_running = False
        else:
            pygame.draw.rect(screen, BUTTON_COLOR, level1_button_rect)

        # Draw Level 2 Button
        if level2_button_rect.collidepoint(mouse):
            pygame.draw.rect(screen, BUTTON_HOVER_COLOR, level2_button_rect)
            if click[0] == 1:  # Left mouse button clicked
                selected_level = 2
                menu_running = False
        else:
            pygame.draw.rect(screen, BUTTON_COLOR, level2_button_rect)

        # Draw button labels
        draw_text("Level 1", font, WHITE, screen, level1_button_rect.x + 100, level1_button_rect.y + 10)
        draw_text("Level 2", font, WHITE, screen, level2_button_rect.x + 100, level2_button_rect.y + 10)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pygame.display.flip()  # Update the display
        clock.tick(30)

    return selected_level


def start_game(selected_level):

    """Start the main game loop with the selected level."""
    # Initialize game elements
    maze = Maze(level=selected_level)

    ghost_start_points = maze.ghost_start_points()
    ghosts = [
        Cruiser(ghost_start_points[0][0], ghost_start_points[0][1], (255, 192, 203)),
        Sniffer(ghost_start_points[1][0], ghost_start_points[1][1], (255, 215, 0)),
        Planner(ghost_start_points[2][0], ghost_start_points[2][1], (255, 0, 0)),
        Trickster(ghost_start_points[3][0], ghost_start_points[3][1], (0, 255, 255))
    ]

    for ghost in ghosts:
        ghost.start(maze.maze_data, Direction.RIGHT)

    (pacman_x, pacman_y) = maze.pac_man_start_point()
    pacman = PacMan(pacman_x, pacman_y)
    pacman.start(maze.maze_data, Direction.RIGHT)

    show_target = False

    # Game loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pacman.stop()
                for ghost in ghosts:
                    ghost.stop()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    pacman.receive_instruction(Direction.LEFT)
                elif event.key == pygame.K_RIGHT:
                    pacman.receive_instruction(Direction.RIGHT)
                elif event.key == pygame.K_UP:
                    pacman.receive_instruction(Direction.UP)
                elif event.key == pygame.K_DOWN:
                    pacman.receive_instruction(Direction.DOWN)

            if event.type == MOVE_EVENT:
                maze.handle_event(event)

            if event.type == GAME_OVER:
                running = False
                maze.update_high_score()
                pacman.stop()
                for ghost in ghosts:
                    ghost.stop()

        screen.fill((0, 0, 0))  # Clear screen with black background

        # Draw game elements
        maze.draw(screen)
        pacman.draw(screen)
        for ghost in ghosts:
            ghost.draw(screen)
            if ghost.target_cell is not None and show_target == True:
                (target_x, target_y) = maze.maze_data.get_center(ghost.target_cell[0], ghost.target_cell[1])
                pygame.draw.circle(screen, ghost.color, (target_x, target_y), ghost.width, 1)
                pygame.draw.line(screen, ghost.color, (target_x, target_y - ghost.height // 2),
                                 (target_x, target_y + ghost.height // 2), 1)
                pygame.draw.line(screen, ghost.color, (target_x - ghost.width // 2, target_y),
                                 (target_x + ghost.width // 2, target_y), 1)

        # Display score
            # Display current score and high score in the same line
            score_text = font.render(f"Score: {maze.player_score}", True, FONT_COLOR)
            high_score_text = font.render(f"High Score: {maze.high_score}", True, FONT_COLOR)

            # Get widths of the text to position them without overlap
            score_width = score_text.get_width()
            high_score_width = high_score_text.get_width()
            padding = 20  # Space between the two texts

            # Place the texts side-by-side
            screen.blit(score_text, (10, WINDOW_HEIGHT - 30))  # Current score on the left
            screen.blit(high_score_text, (10 + score_width + padding, WINDOW_HEIGHT - 30))  # High score next to it

        pygame.display.flip()  # Update the display

        # Limit the frame rate to 60 frames per second
        clock.tick(90)

    # Quit PyGame
    pygame.quit()
    sys.exit()


# Run the main menu first
selected_level = main_menu()  # Get the selected level from the menu
start_game(selected_level)
