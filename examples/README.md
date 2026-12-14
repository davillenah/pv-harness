# Example projects

Invented data, one project per kind of installation. They show what the harness can do for each; a kind of
installation counts as supported only when its example runs every module of the pipeline. None does yet.

| Example | Calculated | Without a method |
|---|---|---|
| `residential-pitched-roof` (single phase, export, two roof slopes) | resource, module, layout, surface planes, plane losses, inverter, DC, AC, production, economics | - |
| `commercial-flat-roof` (rows spaced for the winter sun) | resource, module, layout, plane losses, row shading, inverter, DC, AC, production, economics | - |
| `ground-mounted` (rows spaced for the winter sun) | resource, module, layout, plane losses, row shading, inverter, DC, AC, production, economics, wind on the array, site loads and foundations, equipment lists, technical specification | - |
| `carport` | resource, module, layout | shading |
| `existing-structure` (one row on an existing roof, two trees to the north) | resource, module, layout, obstacle shading | - |
| `ground-tracker` (horizontal single-axis, backtracking) | resource, module, tracker geometry, inverter | layout, plane losses, DC, AC, production, economics, wind (CHG-071) |
| `rural-off-grid-roof` | resource, module, layout, storage, battery circuit | - |

No example runs the wind study of an existing structure (`wind-action`) or the consolidated report and compliance yet; only `ground-mounted` runs the specification and the lists.
Reports that are produced still carry wording of one installation and country, and say so as an open matter.

`synthetic-radiation.json` replaces the external radiation service in the tests.
