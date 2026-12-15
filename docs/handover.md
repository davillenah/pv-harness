# Design handover

This harness resolves the design. Diagrams, plans, 3D and BIM models, and any CAD tool or MCP server belong to an
independent harness, which receives one envelope of the communication contract.

```
python harness.py run projects/<project>
python harness.py handoff projects/<project> --profile cad-bim
```

The result is `.pvharness/build/handoff/cad-bim.json` inside the project. The requested names are listed in
`handoffs/cad-bim.json`; asking for something nobody publishes is an error.

## Coordinates
- Origin: start of the structure, on its axis. East is x, north is y, metres.
- `layout.frame` gives the bearing of the row, clockwise from north.
- `layout.placements`: one entry per module (`M001` onwards from the start), with centre along and across the axis,
  centre east and north, and plan size along and across (across is the horizontal projection).
- `dc.strings`: modules of every string, inverter and input, and circuit length.
- `dc.inverter_position`: distance along the axis and height.
- `shading.obstacles` uses the same frame.

## Limits
- Positions follow the layout rules of FV-MC-03. The shading and DC studies still use their own simplified
  spacing, so cable lengths are estimates.
- The file holds project data: it stays with the project and is never committed.

## Profile keys
`consumer`, `outputs` (all required), `optional` (extra names sent only when the project publishes them) and `may_omit` (names of `outputs` that keep their place and may be absent). The earthing data (`earthing.system`, `earthing.family`, `earthing.max_resistance`, `protection.rcd_ma`, `dc.bonding_section`) are optional names of `cad-bim`: the drawing harness draws the earthing diagram FV-DU-04 from them (CHG-245). In `cad-bim` the geometry is required and the electrical design (`grid.profile`, `load.profile`, `inverter.*`, `dc.*`, `ac.*`) may be absent: an installation without that design still hands over its geometry.
