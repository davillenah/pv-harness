# Findings

Internal technical findings. External facts with sources go to `knowledge/research.json` instead.

## FND-001 Wind suction against module capacity
- Context: wind module. Impact: a selected PV module may not cover edge suction with its catalogue rear load.
- Limitation: certified clamping loads were not obtained. Solution: the report states it; the engineer decides.

## FND-002 Structural allowance unknown
- Context: tilt feedback. Impact: tilt is never changed automatically until the admissible uplift is entered.
- Solution: parameter `tilt_policy.max_structure_uplift_kn`.

## FND-003 Weather data must follow the plane
- Context: solar resource. Impact: changing tilt or azimuth needs new data for that plane.
- Solution: the module requests it and caches the response; offline runs fail rather than reuse another plane.

## FND-004 Fixed images drift from the calculation
- Context: report figures. Impact: static diagrams kept old values after a design change.
- Solution: figures that carry values are drawn from code.

## FND-005 Floating point noise in clipping
- Context: inverter selection. Impact: a comparison of two zero clipping values failed by 1e-13.
- Solution: tolerance in the test.

## FND-006 Heuristic privacy check
- Context: publishing. Limitation: only known identity terms and file types are detected.
- Solution: add extra terms in the unversioned `private-terms.json` and review the file list before publishing.
