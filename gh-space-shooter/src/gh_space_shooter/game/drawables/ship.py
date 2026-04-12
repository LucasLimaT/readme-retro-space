"""Player ship object.

Original: https://github.com/czl9707/gh-space-shooter
Modified by Lucas Taveira — redesigned as a flying wing shape.
"""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from ...constants import SHIP_POSITION_Y, SHIP_SPEED
from .drawable import Drawable

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext

# Hull colors (grayscale stealth palette)
HULL_MAIN    = (0x4A, 0x4A, 0x4A)  # corpo principal
HULL_SHADOW  = (0x22, 0x22, 0x22)  # sombra e contorno
HULL_SHINE   = (0x88, 0x88, 0x88)  # linha de reflexo central
WING_SHADOW  = (0x33, 0x33, 0x33)  # triângulo de sombra nas asas
COCKPIT_GLASS = (0x0A, 0x0A, 0x0A)  # vidro escuro do cockpit
COCKPIT_GLARE = (0x55, 0x88, 0xAA)  # reflexo azulado no cockpit


class Ship(Drawable):
    """Represents the player's ship."""

    def __init__(self, game_state: "GameState"):
        """Initialize the ship at starting position."""
        self.x: float = 25
        self.target_x = self.x
        self.shoot_cooldown = 0.0
        self.game_state = game_state

    def move_to(self, x: int):
        """Move ship to a new x position."""
        self.target_x = x

    def is_moving(self) -> bool:
        """Check if ship is still moving toward its target."""
        return self.x != self.target_x

    def can_shoot(self) -> bool:
        """Check if shoot cooldown has expired."""
        return self.shoot_cooldown <= 0

    def animate(self, delta_time: float) -> None:
        """Slide ship toward target and tick down shoot cooldown."""
        movement = SHIP_SPEED * delta_time
        if self.x < self.target_x:
            self.x = min(self.x + movement, self.target_x)
        elif self.x > self.target_x:
            self.x = max(self.x - movement, self.target_x)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= delta_time

    def draw(self, draw: ImageDraw.ImageDraw, context: "RenderContext") -> None:
        """Draw a B2-Spirit style flying wing (chevron with W trailing edge)."""
        cell_x, cell_y = context.get_cell_position(self.x, SHIP_POSITION_Y)

        center_x    = cell_x + context.cell_size // 2
        ship_height = context.cell_size
        pixel       = max(1, ship_height // 10)  # smallest meaningful unit

        # Y positions from nose (top) to trailing edge (bottom)
        nose_y              = cell_y
        wing_leading_edge_y = cell_y + int(ship_height * 0.40)
        wing_tip_y          = cell_y + int(ship_height * 0.72)
        fuselage_notch_y    = cell_y + int(ship_height * 0.58)  # the W center dip

        # X distances from center
        nose_half_width      = pixel * 2
        fuselage_half_width  = pixel * 3
        half_wingspan        = int(ship_height * 0.90)

        # Main chevron silhouette (9 points forming the B2 shape)
        chevron = [
            (center_x,                       nose_y),             # nose tip
            (center_x - nose_half_width,     nose_y),             # nose left base
            (center_x - half_wingspan,       wing_leading_edge_y),# left wingtip front
            (center_x - half_wingspan,       wing_tip_y),         # left wingtip rear
            (center_x - fuselage_half_width, fuselage_notch_y),   # W notch left
            (center_x + fuselage_half_width, fuselage_notch_y),   # W notch right
            (center_x + half_wingspan,       wing_tip_y),         # right wingtip rear
            (center_x + half_wingspan,       wing_leading_edge_y),# right wingtip front
            (center_x + nose_half_width,     nose_y),             # nose right base
        ]
        draw.polygon(chevron, fill=HULL_MAIN)
        draw.polygon(chevron, outline=HULL_SHADOW, fill=None)

        # Dark triangle shading on each wing to give depth
        left_wing_triangle = [
            (center_x - fuselage_half_width, fuselage_notch_y),
            (center_x - half_wingspan,       wing_leading_edge_y),
            (center_x - half_wingspan,       wing_tip_y),
        ]
        right_wing_triangle = [
            (center_x + fuselage_half_width, fuselage_notch_y),
            (center_x + half_wingspan,       wing_leading_edge_y),
            (center_x + half_wingspan,       wing_tip_y),
        ]
        draw.polygon(left_wing_triangle,  fill=WING_SHADOW)
        draw.polygon(right_wing_triangle, fill=WING_SHADOW)

        # Stealth panel lines (nose to each wingtip)
        draw.line([(center_x, nose_y), (center_x - half_wingspan, wing_tip_y)], fill=HULL_SHADOW, width=1)
        draw.line([(center_x, nose_y), (center_x + half_wingspan, wing_tip_y)], fill=HULL_SHADOW, width=1)
        draw.line([(center_x - fuselage_half_width, fuselage_notch_y), (center_x - half_wingspan, wing_tip_y)], fill=HULL_SHADOW, width=1)
        draw.line([(center_x + fuselage_half_width, fuselage_notch_y), (center_x + half_wingspan, wing_tip_y)], fill=HULL_SHADOW, width=1)

        # Center symmetry line (subtle shine)
        draw.line([(center_x, nose_y), (center_x, fuselage_notch_y)], fill=HULL_SHINE, width=1)

        # Cockpit window just behind the nose
        cockpit_top    = nose_y + pixel
        cockpit_bottom = nose_y + pixel * 3
        draw.rectangle([center_x - pixel, cockpit_top, center_x + pixel, cockpit_bottom], fill=COCKPIT_GLASS)
        draw.rectangle([center_x - pixel + 1, cockpit_top + 1, center_x, cockpit_bottom - 1], fill=COCKPIT_GLARE)

        # Engine slits embedded in the trailing fuselage
        engine_slit_y = fuselage_notch_y - pixel
        draw.line([(center_x - fuselage_half_width, engine_slit_y), (center_x - pixel, engine_slit_y)], fill=HULL_SHADOW, width=max(1, pixel))
        draw.line([(center_x + pixel, engine_slit_y), (center_x + fuselage_half_width, engine_slit_y)], fill=HULL_SHADOW, width=max(1, pixel))
