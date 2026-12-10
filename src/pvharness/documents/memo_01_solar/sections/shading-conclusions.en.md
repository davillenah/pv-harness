The array has no module-to-module shading. The only obstructions identified are @@OBSTACLES_COUNTED@@, whose height is unknown: depending on it the annual energy loss ranges between @@LOSS_LOW@@ % and @@LOSS_HIGH@@ % (up to @@LOSS_WORST@@ % if the top were @@HEIGHT_WORST@@ m above the modules). The incidence angle loss is @@INCIDENCE_PCT@@ %.

It is recommended to survey the exact height and position of @@OBSTACLES@@. If they turn out to be higher than @@HEIGHT_REVIEW@@ m above the modules, the string design at the @@SECTOR@@ should be confirmed: modules 1 to @@LAST_MODULE_REVIEW@@ would be affected and should belong to strings with the same degree of shading, or be given their own MPPT. The DC design (PV-CR-02, part I) must consider this condition when grouping the first modules at the @@SECTOR@@ into strings and MPPT inputs.

The results do not consider electrical mismatch effects under partial shading; the modules have bypass diodes that limit the loss to the shaded substrings.
