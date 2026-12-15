"""Distribution of the modules in series strings among inverter inputs."""
from dataclasses import dataclass

from pvharness.core.errors import SelectionError


@dataclass(frozen=True)
class Inputs:
    """Inverter inputs actually used by the generator."""

    inverters: int
    mppt_per_inverter: int
    strings_per_mppt: int

    @property
    def strings(self):
        return self.inverters * self.mppt_per_inverter * self.strings_per_mppt


def plan(modules, inputs):
    """String lengths per inverter. Strings sharing an MPPT are identical and lengths differ at most by one; the
    longer strings are shared out among the inverters, so their DC power differs at most by one string step."""
    if modules % inputs.strings_per_mppt:
        raise SelectionError(f"{modules} modules cannot be split in identical strings per MPPT")
    channels = inputs.inverters * inputs.mppt_per_inverter
    base, extra = divmod(modules // inputs.strings_per_mppt, channels)
    if base < 1:
        raise SelectionError(f"{modules} modules are too few for {channels} MPPT inputs")
    size = inputs.mppt_per_inverter
    share, rest = divmod(extra, inputs.inverters)
    longer = [share + (i < rest) for i in range(inputs.inverters)]
    return tuple(tuple(n for n in [base + 1] * longer[i] + [base] * (size - longer[i])
                       for _ in range(inputs.strings_per_mppt))
                 for i in range(inputs.inverters))


def distinct_lengths(string_plan):
    """String lengths present in a plan, longest first."""
    return tuple(sorted({n for inverter in string_plan for n in inverter}, reverse=True))
