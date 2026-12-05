# Example projects

Invented data, one project per kind of installation. They show what the harness can do for each; a kind of
installation counts as supported only when its example runs every module of the pipeline. None does yet.

| Example | Calculated | Without a method |
|---|---|---|
| `residential-pitched-roof` (single phase, export) | resource, module, layout | shading |
| `commercial-flat-roof` | resource | module, layout (no row spacing), shading |
| `ground-mounted` | resource | module, layout (no row spacing), shading |
| `carport` | resource, module, layout | shading |
| `rural-off-grid-roof` | resource, module, layout, storage | - |

The electrical, wind, economic and document modules are not part of these examples yet. Reports that are produced
still carry wording of one installation and country, and say so as an open matter.

`synthetic-radiation.json` replaces the external radiation service in the tests.
