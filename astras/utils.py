"""
module intended for helpers. for now I only have a small helper here which takes these hardcoded lunar alias regions. I found these regions just by inspecting periodograms from many asas targets and reached at this conclusion that they are lunar aliases as they are observed in every dataset albeit with different intensities.
"""

from typing import List
LUNAR_HALF_MIN = 12.0
LUNAR_HALF_MAX = 16.0
LUNAR_MONTH_MIN = 27.0
LUNAR_MONTH_MAX = 31.0

def is_lunar_period(p: float) -> bool:
    if not p or p <= 0:
        return False
    return (LUNAR_HALF_MIN <= p <= LUNAR_HALF_MAX) or (LUNAR_MONTH_MIN <= p <= LUNAR_MONTH_MAX)

