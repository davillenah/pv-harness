"""The lists as CSV files, for spreadsheets. The separator follows the decimal convention of the language."""
import csv

from pvharness.core import language


def write(presenter, directory):
    separator = ";" if language.decimal_comma() else ","
    paths = []
    for name, headers, rows in (("materials", presenter.material_headers(), presenter.material_rows()),
                                ("cables", presenter.text["cable_headers"], presenter.cable_rows())):
        path = directory / f"{name}.csv"
        with open(path, "w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=separator)
            writer.writerow(headers)
            writer.writerows(rows)
        paths.append(path)
    return paths
