"""Enemy objects representing contribution graph commits.

Original: https://github.com/czl9707/gh-space-shooter
Modified by Lucas Taveira — redesigned as retro-style alien sprites.
"""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from .drawable import Drawable
from .explosion import Explosion

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext


class Enemy(Drawable):
    """A commit represented as a Space Invaders-style enemy."""

    def __init__(self, x: int, y: int, health: int, game_state: "GameState"):
        """
        Args:
            x: Week column in the contribution grid (0-51)
            y: Day row in the contribution grid (0-6, Sun-Sat)
            health: Commit level / hits to destroy (1-4)
            game_state: Reference used to remove self and spawn explosions
        """
        self.x = x
        self.y = y
        self.health = health
        self.game_state = game_state

    def take_damage(self) -> None:
        """Reduce health by 1 and destroy self when health reaches zero."""
        self.health -= 1
        if self.health <= 0:
            self.game_state.explosions.append(Explosion(self.x, self.y, "large", self.game_state))
            self.game_state.enemies.remove(self)

    def animate(self, delta_time: float) -> None:
        """Enemies are stationary — no animation needed."""
        pass

    def draw(self, draw: ImageDraw.ImageDraw, context: "RenderContext") -> None:
        """Draw a Space Invaders-style sprite using the commit's health color."""
        cell_x, cell_y = context.get_cell_position(self.x, self.y)
        cell_size = context.cell_size

        body_color = context.enemy_colors.get(self.health, context.enemy_colors[1])
        eye_color  = tuple(max(0, channel - 60) for channel in body_color)

        pixel = max(1, cell_size // 6)  # smallest unit for this sprite

        center_x = cell_x + cell_size // 2
        center_y = cell_y + cell_size // 2

        # Central body block
        draw.rectangle(
            [center_x - pixel*2, center_y - pixel*2, center_x + pixel*2, center_y + pixel*2],
            fill=body_color,
        )

        # Head (narrow block above body)
        draw.rectangle(
            [center_x - pixel, cell_y, center_x + pixel, center_y - pixel],
            fill=body_color,
        )

        # Antennas (two thin lines above the head)
        draw.rectangle([center_x - pixel*2, cell_y,        center_x - pixel*2, cell_y + pixel], fill=body_color)
        draw.rectangle([center_x + pixel*2, cell_y,        center_x + pixel*2, cell_y + pixel], fill=body_color)

        # Arms (horizontal bars on each side of the body)
        draw.rectangle([cell_x,             center_y - pixel, center_x - pixel*2, center_y + pixel], fill=body_color)
        draw.rectangle([center_x + pixel*2, center_y - pixel, cell_x + cell_size, center_y + pixel], fill=body_color)

        # Legs (two feet at the bottom)
        draw.rectangle([center_x - pixel*3, center_y + pixel, center_x - pixel*2, cell_y + cell_size], fill=body_color)
        draw.rectangle([center_x + pixel*2, center_y + pixel, center_x + pixel*3, cell_y + cell_size], fill=body_color)

        # Eyes (two dark squares inside the body)
        draw.rectangle([center_x - pixel*2 + 1, center_y - pixel*2 + 1, center_x - pixel - 1, center_y - pixel - 1], fill=eye_color)
        draw.rectangle([center_x + pixel   + 1, center_y - pixel*2 + 1, center_x + pixel*2-1, center_y - pixel - 1], fill=eye_color)
