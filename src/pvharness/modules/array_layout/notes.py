"""What the areas table cannot show: how rows are spaced and which surfaces have their own plane."""
from pathlib import Path

from pvharness.core import language
from pvharness.core.formatting import compact, row_pitch
from pvharness.core.storage import read_json
from pvharness.shared.geometry import SpacedLayout


def lines(context, study, plan):
    """Sentences for the report; none for coplanar rows on one plane."""
    words = read_json(Path(__file__).parent / f"notes.{language.current()}.json")
    found, spacing, layout = [], context.geometry.spacing, study.chosen.layout
    if isinstance(layout, SpacedLayout):
        key = "pitch_declared" if spacing.pitch_m is not None else "pitch_hours"
        hours = "" if spacing.no_shade_hours is None else compact(spacing.no_shade_hours)
        found.append(words[key].format(rows=layout.rows, pitch=row_pitch(layout.row_step_m), hours=hours))
    found += [words["plane"].format(area=z.name, tilt=compact(z.tilt_deg), azimuth=compact(z.azimuth_deg))
              for z in plan.zones if z.tilt_deg is not None]
    return found
