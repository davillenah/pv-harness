# Introduction

The purpose of this study is to identify the standards and regulations that apply to the photovoltaic system and to verify, requirement by requirement, how the project complies with them, referring to the calculation report where each point is demonstrated.

A photovoltaic system connected @@CONNECTION_CONTEXT@@ must satisfy technical standards for electrical installations, equipment safety and wind action, and must also fit the regulatory framework for electricity supply and occupational safety. Meeting these demands is a condition for approving the project and commissioning it.

No new calculations are made in this report: the information of the other reports is arranged in a compliance matrix, in which each requirement is classified as met, conditional on a confirmation, or pending a procedure or external verification.

The final result of the study is the compliance matrix, the list of pending items and the verifications required before commissioning.

# Design data

The project being verified is summarized in the following table.

| **Parameter** | **Value** |
|---|---|
| Location | @@LOCATION@@ |
| Array power | @@GENERATOR@@ |
| Inverter power | @@INVERTERS@@ |
| Operating regime | @@REGIME@@ |
| Earthing system | @@EARTHING@@ |
| Storage | @@STORAGE@@ |

# General calculation methodology

The compliance check compares each applicable requirement with the solution adopted in the project and with the report that demonstrates it.

## Purpose of the methodology

The methodology places each requirement in a category according to its degree of compliance, so that the points still open before commissioning are clearly identified.

## General sequence

The verification sequence adopted is the following:

![Sequence for verifying standards and regulatory compliance](./assets/regulatory_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figure 1. Sequence for verifying standards and regulatory compliance.
:::

The state of each requirement is summarized in the results and becomes the list of pending items of the consolidated report.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| Met | Requirement demonstrated in a calculation report | - |
| Conditional | Met if a data item or document is confirmed | - |
| Pending | Requires a procedure or external verification | - |
| Information | Does not constrain the design | - |

## Models and criteria adopted

@@TABLE_CRITERIA@@

@@REGULATORY_NOTE@@

## Formulation

For each standard or regulation the table gives its scope, the applicable requirement, how the project meets it and its state: **Met** (demonstrated in a report), **Conditional** (met if a data item or document is confirmed) or **Pending** (requires a procedure or external verification).

## Scope of the methodology

This report verifies the compliance of the project with standards and regulations. It does not include:

- procedures before the utility;
- municipal permits;
- equipment certification;
- the economic evaluation.

These analyses are developed in specific complementary documents.

# Calculation

## Electrical installation

@@TABLE_ELECTRICAL@@

## Equipment

@@TABLE_EQUIPMENT@@

## Structure and wind

@@TABLE_STRUCTURE@@

## Regulatory framework for electricity supply

@@TABLE_REGULATORY@@

## Verifications before commissioning

@@VERIFICATIONS@@

# Results

@@TABLE_COUNTS@@

![Regulatory compliance status of the project](./assets/compliance_state.png){ width=60% }

::: {custom-style="Anexo"}
Figure 2. Regulatory compliance status of the project.
:::

# Conclusions

@@CONCLUSION@@

# References

@@REFERENCES@@

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Location | @@INPUT_LOCATION@@ |
| Array | @@INPUT_GENERATOR@@ |
| Inverters | @@INPUT_INVERTERS@@ |
| Operating regime | @@INPUT_REGIME@@ |
| Earthing system | @@EARTHING@@ |

## Annex B - Graphical evidence

### Compliance status

![Regulatory compliance status of the project](./assets/compliance_state.png)

### Calculation diagrams

![Sequence for verifying standards and regulatory compliance](./assets/regulatory_sequence.png)

## Annex C - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| Met | Requirement demonstrated in a report | - |
| Conditional | Met if a data item or document is confirmed | - |
| Pending | Requires a procedure or external verification | - |
