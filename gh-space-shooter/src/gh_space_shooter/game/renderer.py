"""Renderer for drawing game frames using Pillow.

Original: https://github.com/czl9707/gh-space-shooter
Modified by Lucas Taveira — added contribution grid background, day labels and title.
"""

from PIL import Image, ImageDraw, ImageFont

from ..constants import NUM_DAYS, NUM_WEEKS, SHIP_POSITION_Y
from .game_state import GameState
from .render_context import RenderContext

WATERMARK_TEXT = "czl9707/gh-space-shooter | mod. by Lucas Taveira"
DAYS_OF_WEEK = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
LABEL_COLOR = (140, 148, 160, 255)


class Renderer:
    """Renders game state as PIL Images."""

    def __init__(self, game_state: GameState, render_context: RenderContext, watermark: bool = False):
        self.game_state = game_state
        self.context = render_context
        self.watermark = watermark

        cell_step = self.context.cell_size + self.context.cell_spacing
        self.canvas_width  = NUM_WEEKS * cell_step + 2 * self.context.padding
        self.canvas_height = SHIP_POSITION_Y * cell_step + 2 * self.context.padding

    def render_frame(self) -> Image.Image:
        """Render the current game state as a single image frame."""
        background = Image.new("RGB", (self.canvas_width, self.canvas_height), self.context.background_color)

        overlay = Image.new("RGBA", (self.canvas_width, self.canvas_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay, "RGBA")

        self._draw_contribution_grid(draw)
        self.game_state.draw(draw, self.context)

        if self.watermark:
            self._draw_watermark(draw)

        return Image.alpha_composite(background.convert("RGBA"), overlay).convert("RGB")

    def _draw_contribution_grid(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw the GitHub contribution graph as a faint background grid."""
        font = ImageFont.load_default()
        cell_size    = self.context.cell_size
        cell_spacing = self.context.cell_spacing
        padding      = self.context.padding
        cell_step    = cell_size + cell_spacing
        ghost_cell_color = (*self.context.grid_color, 180)

        # Empty cells forming the contribution grid background
        for week in range(NUM_WEEKS):
            for day in range(NUM_DAYS):
                cell_left   = padding + week * cell_step
                cell_top    = padding + day  * cell_step
                cell_right  = cell_left + cell_size
                cell_bottom = cell_top  + cell_size
                draw.rounded_rectangle([cell_left, cell_top, cell_right, cell_bottom], radius=2, fill=ghost_cell_color)

        # Day-of-week labels on the left side
        for day_index, day_name in enumerate(DAYS_OF_WEEK):
            label_x = padding - 28
            label_y = padding + day_index * cell_step + cell_size // 4
            draw.text((label_x, label_y), day_name, font=font, fill=LABEL_COLOR)

        # "GitHub Contributions" title centered above the grid
        title = "GitHub Contributions"
        title_width = draw.textbbox((0, 0), title, font=font)[2]
        title_x = padding + (NUM_WEEKS * cell_step - title_width) // 2
        title_y = padding - 12
        draw.text((title_x, title_y), title, font=font, fill=LABEL_COLOR)

    def _draw_watermark(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw a subtle watermark in the bottom-right corner."""
        font           = ImageFont.load_default()
        watermark_color = (100, 100, 100, 128)
        margin         = 5

        text_bbox   = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
        text_width  = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        watermark_x = self.canvas_width  - text_width  - margin
        watermark_y = self.canvas_height - text_height - margin

        draw.text((watermark_x, watermark_y), WATERMARK_TEXT, font=font, fill=watermark_color)
