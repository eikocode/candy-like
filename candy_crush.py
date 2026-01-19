#!/usr/bin/env python3
"""
Candy Crush-like Game
A simple match-3 puzzle game with animations using Pygame.
"""

import pygame
import random
import sys
from enum import Enum
from typing import Optional, List, Tuple, Set

# Initialize Pygame
pygame.init()

# Constants
GRID_SIZE = 8
CELL_SIZE = 70
MARGIN = 50
WINDOW_WIDTH = GRID_SIZE * CELL_SIZE + 2 * MARGIN
WINDOW_HEIGHT = GRID_SIZE * CELL_SIZE + 2 * MARGIN + 60
FPS = 60

# Colors for candies
CANDY_COLORS = [
    (255, 50, 50),    # Red
    (50, 255, 50),    # Green
    (50, 50, 255),    # Blue
    (255, 255, 50),   # Yellow
    (255, 50, 255),   # Purple
    (50, 255, 255),   # Cyan
]

# Background and UI colors
BG_COLOR = (40, 40, 60)
GRID_BG_COLOR = (30, 30, 50)
SELECTION_COLOR = (255, 255, 255)
TEXT_COLOR = (255, 255, 255)


class GameState(Enum):
    IDLE = 1
    SELECTED = 2
    SWAPPING = 3
    CHECKING = 4
    REMOVING = 5
    FALLING = 6
    REFILLING = 7


class Candy:
    def __init__(self, color_index: int, row: int, col: int):
        self.color_index = color_index
        self.color = CANDY_COLORS[color_index]
        self.row = row
        self.col = col
        # Pixel positions for animation
        self.x = col * CELL_SIZE + MARGIN + CELL_SIZE // 2
        self.y = row * CELL_SIZE + MARGIN + CELL_SIZE // 2
        self.target_x = self.x
        self.target_y = self.y
        self.scale = 1.0
        self.alpha = 255
        self.removing = False

    def update_target(self):
        """Update target position based on grid position."""
        self.target_x = self.col * CELL_SIZE + MARGIN + CELL_SIZE // 2
        self.target_y = self.row * CELL_SIZE + MARGIN + CELL_SIZE // 2

    def move_towards_target(self, speed: float = 0.2) -> bool:
        """Move candy towards target position. Returns True if reached."""
        dx = self.target_x - self.x
        dy = self.target_y - self.y

        if abs(dx) < 1 and abs(dy) < 1:
            self.x = self.target_x
            self.y = self.target_y
            return True

        self.x += dx * speed
        self.y += dy * speed
        return False

    def draw(self, screen: pygame.Surface):
        """Draw the candy on screen."""
        if self.alpha <= 0:
            return

        radius = int((CELL_SIZE // 2 - 5) * self.scale)
        if radius <= 0:
            return

        # Create a surface for the candy with alpha
        candy_surface = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)

        # Draw shadow
        shadow_color = (0, 0, 0, min(100, self.alpha // 2))
        pygame.draw.circle(candy_surface, shadow_color,
                          (radius + 5 + 3, radius + 5 + 3), radius)

        # Draw main candy
        candy_color = (*self.color, self.alpha)
        pygame.draw.circle(candy_surface, candy_color,
                          (radius + 5, radius + 5), radius)

        # Draw highlight
        highlight_color = (255, 255, 255, min(150, self.alpha // 2))
        pygame.draw.circle(candy_surface, highlight_color,
                          (radius + 5 - radius // 3, radius + 5 - radius // 3),
                          radius // 3)

        # Blit to screen
        screen.blit(candy_surface,
                   (int(self.x) - radius - 5, int(self.y) - radius - 5))


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Candy Crush")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)

        self.grid: List[List[Optional[Candy]]] = []
        self.state = GameState.IDLE
        self.selected: Optional[Tuple[int, int]] = None
        self.swap_pair: Optional[Tuple[Tuple[int, int], Tuple[int, int]]] = None
        self.matches: Set[Tuple[int, int]] = set()
        self.score = 0
        self.swap_back = False

        self.init_grid()

    def init_grid(self):
        """Initialize the grid with random candies, avoiding initial matches."""
        self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                available_colors = list(range(len(CANDY_COLORS)))

                # Avoid creating matches during initialization
                if col >= 2:
                    if (self.grid[row][col-1] and self.grid[row][col-2] and
                        self.grid[row][col-1].color_index == self.grid[row][col-2].color_index):
                        color_to_remove = self.grid[row][col-1].color_index
                        if color_to_remove in available_colors:
                            available_colors.remove(color_to_remove)

                if row >= 2:
                    if (self.grid[row-1][col] and self.grid[row-2][col] and
                        self.grid[row-1][col].color_index == self.grid[row-2][col].color_index):
                        color_to_remove = self.grid[row-1][col].color_index
                        if color_to_remove in available_colors:
                            available_colors.remove(color_to_remove)

                color_index = random.choice(available_colors)
                self.grid[row][col] = Candy(color_index, row, col)

    def get_cell_from_pos(self, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Convert screen position to grid cell."""
        x, y = pos
        col = (x - MARGIN) // CELL_SIZE
        row = (y - MARGIN) // CELL_SIZE

        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return (row, col)
        return None

    def are_adjacent(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Check if two positions are adjacent."""
        r1, c1 = pos1
        r2, c2 = pos2
        return abs(r1 - r2) + abs(c1 - c2) == 1

    def start_swap(self, pos1: Tuple[int, int], pos2: Tuple[int, int]):
        """Start swapping animation between two candies."""
        self.state = GameState.SWAPPING
        self.swap_pair = (pos1, pos2)

        candy1 = self.grid[pos1[0]][pos1[1]]
        candy2 = self.grid[pos2[0]][pos2[1]]

        if candy1 and candy2:
            # Swap grid positions
            candy1.row, candy1.col = pos2
            candy2.row, candy2.col = pos1
            candy1.update_target()
            candy2.update_target()

            # Swap in grid
            self.grid[pos1[0]][pos1[1]] = candy2
            self.grid[pos2[0]][pos2[1]] = candy1

    def find_matches(self) -> Set[Tuple[int, int]]:
        """Find all matching candies (3 or more in a row)."""
        matches = set()

        # Check horizontal matches
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE - 2):
                if self.grid[row][col] and self.grid[row][col+1] and self.grid[row][col+2]:
                    if (self.grid[row][col].color_index ==
                        self.grid[row][col+1].color_index ==
                        self.grid[row][col+2].color_index):
                        matches.add((row, col))
                        matches.add((row, col+1))
                        matches.add((row, col+2))

        # Check vertical matches
        for row in range(GRID_SIZE - 2):
            for col in range(GRID_SIZE):
                if self.grid[row][col] and self.grid[row+1][col] and self.grid[row+2][col]:
                    if (self.grid[row][col].color_index ==
                        self.grid[row+1][col].color_index ==
                        self.grid[row+2][col].color_index):
                        matches.add((row, col))
                        matches.add((row+1, col))
                        matches.add((row+2, col))

        return matches

    def start_removing(self, matches: Set[Tuple[int, int]]):
        """Start the removal animation for matched candies."""
        self.state = GameState.REMOVING
        self.matches = matches

        for row, col in matches:
            if self.grid[row][col]:
                self.grid[row][col].removing = True

        self.score += len(matches) * 10

    def apply_gravity(self) -> bool:
        """Apply gravity to make candies fall. Returns True if any candy moved."""
        moved = False

        for col in range(GRID_SIZE):
            # Find empty spaces and move candies down
            empty_row = GRID_SIZE - 1

            for row in range(GRID_SIZE - 1, -1, -1):
                if self.grid[row][col] is not None:
                    if row != empty_row:
                        # Move candy down
                        candy = self.grid[row][col]
                        candy.row = empty_row
                        candy.update_target()
                        self.grid[empty_row][col] = candy
                        self.grid[row][col] = None
                        moved = True
                    empty_row -= 1

        return moved

    def refill_grid(self):
        """Refill empty spaces with new candies from above."""
        for col in range(GRID_SIZE):
            empty_count = 0
            for row in range(GRID_SIZE):
                if self.grid[row][col] is None:
                    empty_count += 1

            # Create new candies above the grid
            new_row = -1
            for row in range(GRID_SIZE):
                if self.grid[row][col] is None:
                    color_index = random.randint(0, len(CANDY_COLORS) - 1)
                    candy = Candy(color_index, row, col)
                    # Start position above the grid
                    candy.y = new_row * CELL_SIZE + MARGIN + CELL_SIZE // 2
                    candy.update_target()
                    self.grid[row][col] = candy
                    new_row -= 1

    def update(self):
        """Update game state and animations."""
        if self.state == GameState.SWAPPING:
            # Update swap animation
            all_done = True
            for row in range(GRID_SIZE):
                for col in range(GRID_SIZE):
                    if self.grid[row][col]:
                        if not self.grid[row][col].move_towards_target(0.25):
                            all_done = False

            if all_done:
                # Check for matches after swap
                matches = self.find_matches()
                if matches:
                    self.swap_back = False
                    self.start_removing(matches)
                elif not self.swap_back:
                    # No matches, swap back
                    self.swap_back = True
                    if self.swap_pair:
                        self.start_swap(self.swap_pair[1], self.swap_pair[0])
                else:
                    # Already swapped back
                    self.swap_back = False
                    self.swap_pair = None
                    self.state = GameState.IDLE

        elif self.state == GameState.REMOVING:
            # Update removal animation
            all_done = True
            for row, col in self.matches:
                candy = self.grid[row][col]
                if candy:
                    candy.scale -= 0.05
                    candy.alpha -= 15
                    if candy.scale > 0 or candy.alpha > 0:
                        all_done = False

            if all_done:
                # Remove matched candies
                for row, col in self.matches:
                    self.grid[row][col] = None
                self.matches = set()
                self.state = GameState.FALLING

        elif self.state == GameState.FALLING:
            # Apply gravity
            self.apply_gravity()
            self.refill_grid()
            self.state = GameState.CHECKING

        elif self.state == GameState.CHECKING:
            # Wait for candies to settle
            all_done = True
            for row in range(GRID_SIZE):
                for col in range(GRID_SIZE):
                    if self.grid[row][col]:
                        if not self.grid[row][col].move_towards_target(0.2):
                            all_done = False

            if all_done:
                # Check for new matches
                matches = self.find_matches()
                if matches:
                    self.start_removing(matches)
                else:
                    self.state = GameState.IDLE

    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click."""
        if self.state != GameState.IDLE:
            return

        cell = self.get_cell_from_pos(pos)
        if cell is None:
            self.selected = None
            return

        if self.selected is None:
            self.selected = cell
        else:
            if cell == self.selected:
                self.selected = None
            elif self.are_adjacent(self.selected, cell):
                self.start_swap(self.selected, cell)
                self.selected = None
            else:
                self.selected = cell

    def draw(self):
        """Draw the game."""
        self.screen.fill(BG_COLOR)

        # Draw grid background
        grid_rect = pygame.Rect(MARGIN - 5, MARGIN - 5,
                               GRID_SIZE * CELL_SIZE + 10,
                               GRID_SIZE * CELL_SIZE + 10)
        pygame.draw.rect(self.screen, GRID_BG_COLOR, grid_rect, border_radius=10)

        # Draw grid lines
        for i in range(GRID_SIZE + 1):
            x = MARGIN + i * CELL_SIZE
            y = MARGIN + i * CELL_SIZE
            pygame.draw.line(self.screen, (50, 50, 70),
                           (MARGIN, y), (MARGIN + GRID_SIZE * CELL_SIZE, y))
            pygame.draw.line(self.screen, (50, 50, 70),
                           (x, MARGIN), (x, MARGIN + GRID_SIZE * CELL_SIZE))

        # Draw selection highlight
        if self.selected and self.state == GameState.IDLE:
            row, col = self.selected
            rect = pygame.Rect(col * CELL_SIZE + MARGIN + 2,
                             row * CELL_SIZE + MARGIN + 2,
                             CELL_SIZE - 4, CELL_SIZE - 4)
            pygame.draw.rect(self.screen, SELECTION_COLOR, rect, 3, border_radius=5)

        # Draw candies
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    self.grid[row][col].draw(self.screen)

        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (MARGIN, WINDOW_HEIGHT - 45))

        # Draw state indicator (for debugging)
        state_text = self.font.render(f"Click adjacent candies to swap", True, (150, 150, 150))
        self.screen.blit(state_text, (MARGIN + 200, WINDOW_HEIGHT - 45))

        pygame.display.flip()

    def run(self):
        """Main game loop."""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        # Reset game
                        self.score = 0
                        self.selected = None
                        self.state = GameState.IDLE
                        self.init_grid()

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


def main():
    print("Candy Crush-like Game")
    print("=" * 30)
    print("Controls:")
    print("  - Click a candy to select it")
    print("  - Click an adjacent candy to swap")
    print("  - Match 3 or more candies to score")
    print("  - Press 'R' to reset the game")
    print("  - Press 'ESC' to quit")
    print("=" * 30)

    game = Game()
    game.run()


if __name__ == "__main__":
    main()
