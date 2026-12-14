"""Microsoft Word and Excel through PowerShell, when the machine has them: contents updated and PDF export,
quotation sheet blanked for the client. Without them the issue says what it could not do."""
import shutil
import subprocess
import tempfile
from pathlib import Path

from pvharness.issuing.word import IssueError


def available():
    return bool(shutil.which("pwsh") or shutil.which("powershell"))


def _run(script, timeout):
    shell = shutil.which("pwsh") or shutil.which("powershell")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "office.ps1"
        path.write_text(script, encoding="utf-8-sig")
        done = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-File", str(path)], capture_output=True,
                              text=True, timeout=timeout)
    if done.returncode:
        raise IssueError(done.stderr.strip() or done.stdout.strip())
    return done.stdout


def _quote(path):
    return "'" + str(path).replace("'", "''") + "'"


def to_pdf(documents):
    """Update the contents of every Word document and export it to PDF beside it."""
    if not documents:
        return ""
    items = ",".join(_quote(d) for d in documents)
    return _run(f"""$ErrorActionPreference='Stop'
$w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
try {{ foreach($p in @({items})){{
  $d=$w.Documents.Open($p)
  foreach($t in $d.TablesOfContents){{ $t.Update() }}
  $d.Save()
  $d.ExportAsFixedFormat([IO.Path]::ChangeExtension($p,'.pdf'),17)
  "pdf: $([IO.Path]::GetFileNameWithoutExtension($p)) $($d.ComputeStatistics(2)) pages"
  $d.Close(0) }} }} finally {{ $w.Quit() }}""", 900)


def _last_row(rules):
    end = rules.get("end_text")
    return (f"$fin=$ws.Range('{rules.get('end_column', 'A')}1:{rules.get('end_column', 'A')}2000').Find({_quote(end)}).Row+{int(rules.get('end_offset', 0))}"
            if end else "$fin=$ws.UsedRange.Rows.Count")


def fill_quantities(workbook, rules, quantities, pattern):
    """Write the quantity of every row that names an item of the lists; returns (items found, changes), where a
    change is (row, item, old text, new value)."""
    column = rules.get("items_column") or rules.get("notes_column")
    if not column:
        raise IssueError("project.issue.quotation: give items_column (or notes_column), where each row names its item")
    table = "; ".join(f"{_quote(item)}={float(value)!r}" for item, value in quantities.items())
    out = _run(f"""$ErrorActionPreference='Stop'
$q=@{{ {table} }}
$x=New-Object -ComObject Excel.Application; $x.Visible=$false; $x.DisplayAlerts=$false
try {{
  $wb=$x.Workbooks.Open({_quote(workbook)}); $ws=$wb.Worksheets.Item(1)
  {_last_row(rules)}
  foreach($r in {int(rules.get('first_row', 1))}..$fin){{
    $m=[regex]::Match($ws.Range("{column}$r").Text, {_quote(pattern)})
    if(-not $m.Success){{ continue }}
    $i=$m.Groups[1].Value; "found`t$i"
    if(-not $q.ContainsKey($i)){{ continue }}
    $c=$ws.Range("{rules['quantity_column']}$r"); $old=$c.Text
    if($c.Value2 -ne $q[$i]){{ $c.Value2=$q[$i]; "changed`t$r`t$i`t$old`t$($q[$i])" }}
  }}
  $x.CalculateFull(); $wb.Save(); $wb.Close($false)
}} finally {{ $x.Quit() }}""", 600)
    found, changes = [], []
    for line in out.splitlines():
        parts = line.split("\t")
        if parts[0] == "found":
            found.append(parts[1])
        elif parts[0] == "changed":
            changes.append((int(parts[1]), parts[2], parts[3], parts[4]))
    return found, changes


def blank_quantities(workbook, rules):
    """Client copy of the quotation sheet: quantities blank except lump-sum items, which get 1; notes cleaned."""
    removals = " ".join(f"-replace {_quote(p)},''" for p in rules.get("notes_remove", []))
    last = _last_row(rules)
    notes = rules.get("notes_column")
    clean = (f"""    $u=$ws.Range("{notes}$r"); $t=$u.Text; $n=($t {removals}).Trim(' ','.')
    if($n -ne $t){{ if($n){{ $u.Value2=[string]$n }} else {{ [void]$u.MergeArea.ClearContents() }} }}"""
             if notes and removals else "")
    formula = rules.get("formula_column")
    skip = f'if(-not $ws.Range("{formula}$r").HasFormula){{ continue }}' if formula else ""
    return _run(f"""$ErrorActionPreference='Stop'
$x=New-Object -ComObject Excel.Application; $x.Visible=$false; $x.DisplayAlerts=$false
try {{
  $wb=$x.Workbooks.Open({_quote(workbook)}); $ws=$wb.Worksheets.Item(1)
  {last}
  $gl=0; $vac=0
  foreach($r in {int(rules.get('first_row', 1))}..$fin){{
    {skip}
    if($ws.Range("{rules['unit_column']}$r").Text -eq {_quote(rules.get('lump_sum', 'gl'))}){{ $ws.Range("{rules['quantity_column']}$r").Value2=1; $gl++ }}
    elseif($ws.Range("{rules['quantity_column']}$r").Text -ne ''){{ [void]$ws.Range("{rules['quantity_column']}$r").MergeArea.ClearContents(); $vac++ }}
{clean}
  }}
  $x.CalculateFull(); $wb.Save(); "quotation: $gl lump-sum items at 1, $vac quantities blank"; $wb.Close($false)
}} finally {{ $x.Quit() }}""", 600)
