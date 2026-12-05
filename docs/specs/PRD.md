# Product requirements

## Purpose
Produce photovoltaic engineering calculation reports from validated project inputs, with traceable results.

## Users
A photovoltaic designer who owns the project data, and the professional who reviews and signs.

## In scope
- Solar resource, module selection, layout, wind, shading (two methods), inverters, DC and AC design,
  production, economics, regulatory compliance and a consolidated report.
- Reports in Spanish or English, rebuilt from templates on every run.
- Equipment and cable lists, and the technical specification for tendering.
- On-grid, off-grid and hybrid projects (off-grid: preliminary sizing), and numbered simulations.
- The complete design as data (placement of every module, strings, equipment, cables) for other harnesses,
  through the communication contract.

## Out of scope
- Single-line and multi-line diagrams, 2D drawings, 3D modelling, CAD and BIM tools and MCP servers: an
  independent harness.
- Approval of engineering.

## Requirements
1. A change in an earlier module propagates through the whole pipeline.
2. Templates hold no project data and are never written by code.
3. Offline runs are reproducible from the cache.
4. Nothing private is published to the repository.
