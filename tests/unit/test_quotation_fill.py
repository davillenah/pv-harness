"""Quantities of the lists written into the quotation sheet at issue (CHG-238)."""
import json
import tempfile
import unittest
from pathlib import Path

from pvharness.core.errors import ProjectError
from pvharness.issuing import office, quotation

MATERIALS = [{"item": "1.01", "quantity": 204}, {"item": "2.01", "quantity": None}, {"item": "", "quantity": 3},
             {"item": "3.01", "quantity": 2}]


class PlanTest(unittest.TestCase):
    def test_numbered_items_with_a_quantity_reach_the_sheet_and_pending_ones_are_reported(self):
        found = quotation.plan(MATERIALS)
        self.assertEqual(found.quantities, {"1.01": 204, "3.01": 2})
        self.assertEqual(found.pending, ("2.01",))
        notes = quotation.report(found, ["1.01"], [(32, "1.01", "100", "204.0")])
        self.assertTrue(any("item 3.01 of the lists is not in the sheet" in n for n in notes))
        self.assertTrue(any("2.01 is still to be defined" in n for n in notes))
        self.assertTrue(any("row 32, item 1.01: 100 -> 204.0" in n for n in notes))

    def test_the_plan_comes_from_the_last_run(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertIsNone(quotation.from_build(temp))
            (Path(temp) / "equipment-lists").mkdir()
            (Path(temp) / "equipment-lists" / "results.json").write_text(json.dumps({"materials": MATERIALS}),
                                                                         encoding="utf-8")
            self.assertEqual(quotation.from_build(temp).quantities["1.01"], 204)

    def test_the_pattern_has_one_group(self):
        self.assertEqual(quotation.pattern({}), quotation.DEFAULT_PATTERN)
        with self.assertRaisesRegex(ProjectError, "one group"):
            quotation.pattern({"items_pattern": "BOM"})


class ItemNumberTest(unittest.TestCase):
    def test_item_numbers_are_unique_and_need_a_header(self):
        from pvharness.core.errors import ParameterError
        from pvharness.modules.equipment_lists import parameters
        with self.assertRaisesRegex(ParameterError, "repeated item 1.01"):
            parameters._numbers([{"item": "1.01"}, {"item": "1.01"}], {"item_header": "Ítem"})
        with self.assertRaisesRegex(ParameterError, "item_header"):
            parameters._numbers([{"item": "1.01"}], {})
        parameters._numbers([{"category": "x"}], {})  # lists without numbers keep working

    def test_the_item_number_reaches_the_published_materials(self):
        from pvharness.modules.equipment_lists import domain
        rows = domain.materials([{"item": "1.01", "category": "G", "description": "{n} m", "specification": "s",
                                  "quantity": "n", "unit": "u"}], {"n": 4})
        self.assertEqual((rows[0].item, rows[0].quantity, rows[0].state), ("1.01", 4, domain.CALCULATED))


def _excel():
    if not office.available():
        return False
    try:
        office._run("$x=New-Object -ComObject Excel.Application; $x.Quit()", 120)
        return True
    except Exception:  # noqa: BLE001 - any failure means no Excel on this machine
        return False


@unittest.skipUnless(_excel(), "Excel not available")
class ExcelFillTest(unittest.TestCase):
    def test_rows_that_name_an_item_take_its_quantity(self):
        with tempfile.TemporaryDirectory() as temp:
            book = Path(temp) / "q.xlsx"
            office._run(f"""$x=New-Object -ComObject Excel.Application; $x.DisplayAlerts=$false
$wb=$x.Workbooks.Add(); $ws=$wb.Worksheets.Item(1)
$ws.Range('O2').Value2=100; $ws.Range('U2').Value2='BOM 1.01'
$ws.Range('O3').Value2=5; $ws.Range('U3').Value2='BOM 2.01'
$ws.Range('O4').Value2=7; $ws.Range('U4').Value2='otro'
$wb.SaveAs({office._quote(book)}, 51); $wb.Close($false); $x.Quit()""", 300)
            rules = {"first_row": 2, "quantity_column": "O", "notes_column": "U"}
            found, changes = office.fill_quantities(book, rules, {"1.01": 204, "3.01": 2}, quotation.DEFAULT_PATTERN)
            self.assertEqual(sorted(found), ["1.01", "2.01"])
            self.assertEqual(changes, [(2, "1.01", "100", "204")])
            again = office.fill_quantities(book, rules, {"1.01": 204}, quotation.DEFAULT_PATTERN)
            self.assertEqual(again[1], [])


if __name__ == "__main__":
    unittest.main()
