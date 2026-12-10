"""Plugin facade of the integrated electrical design (FV-MC-02): one memo from the inverter to the switchboard.

The memo is calculated by four parts that keep their own method, criteria and wording: the inverter comparison
and selection, the DC design, the earthing and protection against indirect contact, and the AC design. Each part
reads what the earlier ones publish, exactly as the separate memos did, so the design values do not change
(``core.composite``). This facade adds what belongs to the memo as a whole: the summary of checks, its verdict, the
figure of the use of each limit and the sections still open.
"""
from pvharness.core.composite import CompositeModule, Part
from pvharness.modules.electrical_design import figures as memo_figures
from pvharness.modules.electrical_design.ac.module import AcDesignModule
from pvharness.modules.electrical_design.dc.module import DcDesignModule
from pvharness.modules.electrical_design.earthing.module import EarthingProtectionModule
from pvharness.modules.electrical_design.inverter.module import InverterSelectionModule
from pvharness.modules.electrical_design.presenter import (Presenter, checks, open_checks, open_matters, open_topics,
                                                           words)

PARTS = (Part("inverter", "INV_", InverterSelectionModule()),
         Part("dc", "DC_", DcDesignModule()),
         Part("earthing", "PE_", EarthingProtectionModule()),
         Part("ac", "AC_", AcDesignModule()))


class ElectricalDesignModule(CompositeModule):
    ID = "electrical-design"
    PARTS = PARTS

    def memo_markers(self, p, results, found):
        return Presenter(results, found).markers()

    def memo_figures(self, p, results, directory):
        said = words()
        verified = checks(results, self.part_markers(results)) + open_checks(said, open_topics(results))
        return [memo_figures.utilisation(verified, said, directory)]

    def memo_blockers(self, p, results):
        return open_matters(open_topics(results))
