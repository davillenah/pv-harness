# Introduction

@@CLAUSE_PURPOSE@@

The study compares values declared in the project inputs with the capacity of the adopted module (@@MODULE@@) and with the test results of the supports. It calculates only what the declared data allow: everything that is missing is listed as an open matter and no value is assumed.

# Design data

## Snow load

| **Parameter** | **Value** |
|---|---|
| Design snow load of the site | @@SNOW_LOAD@@ Pa |
| Source of the snow load | @@SNOW_SOURCE@@ |
| Front test load of the adopted module | @@FRONT_TEST@@ Pa |
| Load safety factor of the design basis | @@SAFETY_FACTOR@@ |

## Corrosion

| **Parameter** | **Value** |
|---|---|
| Corrosion category of the site | @@CORROSION_CATEGORY@@ |
| Source of the category | @@CORROSION_SOURCE@@ |

@@TABLE_MATERIALS@@

## @@CLAUSE_SUPPORT_TESTS@@

| **Parameter** | **Value** |
|---|---|
| Type of support | @@FOUNDATION_KIND@@ |
| Design uplift of the array | @@UPLIFT@@ kN |
| Design horizontal action of the array | @@LATERAL@@ kN |
| Source of the design actions | @@ACTIONS_SOURCE@@ |
| Factor applied to the design actions | @@ACTION_FACTOR@@ |

## Drainage and flood level

| **Parameter** | **Value** |
|---|---|
| Drainage | @@DRAINAGE@@ |
| Flood level above the ground | @@FLOOD_LEVEL@@ m |
| Lowest live part above the ground | @@LIVE_HEIGHT@@ m |
| Clearance required above the flood level | @@FREEBOARD@@ m |

## Natural frequency

| **Parameter** | **Value** |
|---|---|
| Lowest natural frequency of the frame | @@FREQUENCY@@ Hz |
| Frequency below which the frame is flexible | @@THRESHOLD@@ Hz |
| Dynamic response parameter declared | @@RESPONSE@@ |

# General calculation methodology

Each check compares a declared demand with a declared capacity and states what is missing when one of them is not available. The study holds no limit, factor or threshold of its own: every one is read from the inputs, with its source, or from the design basis.

## Variables used

| **Symbol** | **Description** | **Unit** |
|---|---|---|
| $q_s$ | Design snow load of the site | Pa |
| $q_{test}$ | Front test load of the module | Pa |
| $\gamma$ | Load safety factor | - |
| $R_{zone}$ | Test result of a zone (tension or lateral) | kN |
| $F$ | Design action of the array | kN |
| $k$ | Factor applied to the design action | - |
| $n$ | Supports installed | - |
| $f_1$ | Lowest natural frequency of the frame | Hz |
| $f_{lim}$ | Frequency below which the frame is flexible | Hz |

## Models and criteria adopted

| **Model / criterion** | **Application** |
|---|---|
| Declared test load divided by the load safety factor | Capacity of the module against snow |
| Test result against the factored share of the design action | Tension and lateral capacity of each zone |
| Lowest live part against flood level plus required clearance | Site water |
| Frequency against the declared threshold | Rigid or flexible frame |

## Formulation

$$ q_s \leq \frac{q_{test}}{\gamma} $$

$$ k \, \frac{F}{n} \leq R_{zone} $$

$$ f_1 \geq f_{lim} \Rightarrow \text{rigid frame} $$

# Calculation

## Snow load

@@SNOW_STATEMENT@@

## @@CLAUSE_SUPPORT_TESTS@@

@@FOUNDATION_STATEMENT@@

@@TABLE_ZONES@@

## Corrosion

@@CORROSION_STATEMENT@@

## Drainage and flood level

@@WATER_STATEMENT@@

## Natural frequency

@@DYNAMIC_STATEMENT@@

# Results

| **Check** | **Result** |
|---|---|
| Capacity of the module against snow | @@SNOW_CAPACITY@@ Pa |
| Utilisation of that capacity by the snow load | @@SNOW_UTILISATION@@ % |
| Lowest live part above the flood level | @@CLEARANCE@@ m |

## Open matters

@@OPEN_MATTERS@@

# Conclusions

@@CONCLUSION@@

# References

@@SOURCES@@

# Annexes

## Annex A - Input information

| **Parameter** | **Value** |
|---|---|
| Design snow load | @@SNOW_LOAD@@ Pa |
| Corrosion category | @@CORROSION_CATEGORY@@ |
| Design uplift | @@UPLIFT@@ kN |
| Design horizontal action | @@LATERAL@@ kN |
| Flood level | @@FLOOD_LEVEL@@ m |
| Lowest natural frequency | @@FREQUENCY@@ Hz |

## Annex B - Variable traceability

| **Variable** | **Description** | **Unit** |
|---|---|---|
| $q_s$ | Design snow load | Pa |
| $q_{test}$ | Front test load of the module | Pa |
| $F$ | Design action of the array | kN |
| $f_1$ | Lowest natural frequency | Hz |
