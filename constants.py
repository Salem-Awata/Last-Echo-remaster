"""Shared constants for LAST ECHO.

PX_PER_TILE is the ONE place that converts legacy pixel units into grid
cells. Enemy speeds stay as ratios of player speed and distances stay in
tiles, so balance can be retuned here later without editing every system.
"""

PX_PER_TILE = 48

# Extra tiles added to the "2 * radius" lane rule during map validation.
# A lane must fit 2*radius + margin for an enemy class to pass through it.
CLEARANCE_MARGIN = 0.2
