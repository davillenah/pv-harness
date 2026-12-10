"""Plugin facade of the energy production and yield assessment (FV-MC-03): one memo from the resource to the energy.

The memo is calculated by three parts that keep their own method, criteria and wording (``core.composite``): the
incidence and declared obstacle losses of the plane (``site``, optional: a project may take them from the shading study
FV-MC-01), the shade between parallel rows (``rows``, optional: only for rows laid out on a surface) and the production
itself (``production``). This facade adds what belongs to the memo as a whole: the monthly resource published by the
solar study, the IEC 61724-1 indicators, the figures of both and the aspects of the model still open.
"""
from pvharness.core.composite import CompositeModule, Part
from pvharness.core.errors import ParameterError
from pvharness.modules.energy_yield import figures as memo_figures
from pvharness.modules.energy_yield import presenter
from pvharness.modules.energy_yield.production.module import SizingProductionModule
from pvharness.modules.energy_yield.rows.module import RowShadingModule
from pvharness.modules.energy_yield.site.module import SiteLossesModule

PARTS = (Part("site", "INC_", SiteLossesModule(), optional=True),
         Part("rows", "ROW_", RowShadingModule(), optional=True),
         Part("production", "", SizingProductionModule()))


class EnergyYieldModule(CompositeModule):
    ID = "energy-yield"
    PARTS = PARTS

    def before(self, part, p, available):
        if part.name == "site" and "shading.incidence_loss" in available:
            raise ParameterError("energy-yield.site: the shading study (FV-MC-01) of this project already gives the "
                                 "incidence and obstacle losses; remove the section 'site' or that study")
        if part.name == "rows" and not {"layout.areas", "layout.placements"} <= set(available):
            raise ParameterError("energy-yield.rows: the shade between rows needs the layout of the modules "
                                 "(layout.areas and layout.placements)")
        if part.name == "production" and "shading.incidence_loss" not in available:
            raise ParameterError("energy-yield: give the section 'site' or include the shading study (FV-MC-01) "
                                 "that publishes shading.incidence_loss")

    def absent_markers(self, part, results):
        return presenter.absent(part.name, results.available)

    def memo_markers(self, p, results, found):
        return presenter.markers(results)

    def memo_figures(self, p, results, directory):
        said = presenter.words()
        field = results.of("rows").results if results.has("rows") else None
        return [memo_figures.resource(results.available["solar.monthly"], said, directory),
                memo_figures.yields(presenter.monthly_indicators(results), said, directory),
                memo_figures.rows(field, said, directory)]

    def memo_blockers(self, p, results):
        return presenter.open_matters(results)

    def blockers(self, p, results):
        """The production part already says when obstacles are not evaluated: the site part does not repeat it."""
        found = super().blockers(p, results)
        if not results.has("site"):
            return found
        site = results.of("site")
        repeated = set(PARTS[0].module.blockers(site.parameters, site.results))
        return [item for item in found if item not in repeated]
