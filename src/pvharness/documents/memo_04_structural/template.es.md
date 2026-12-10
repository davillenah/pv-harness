<!--
Memoria FV-MC-04: cálculo estructural, cargas de viento, nieve y condiciones del sitio. Documento escrito con los
marcadores de la acción del viento (WA_), de las cargas del sitio y fundaciones (SL_), de las bases de diseño (DB_), del
recurso solar (SR_) y de la selección de módulos (MS_). Una parte que no aplica al montaje se reemplaza por su texto de
ausencia. La plantilla no contiene datos del proyecto, solo marcadores.
-->

# 1. Objeto y alcance

La presente memoria establece el análisis de cargas y las verificaciones del sistema de soporte de los módulos fotovoltaicos, de sus fijaciones y de la estructura o el terreno que los recibe. Toma como datos cerrados la geometría de montaje de FV-MC-01 y las dimensiones, el peso y las cargas de ensayo del módulo seleccionado en FV-MC-02. Comprende:

1. las cargas permanentes del módulo y de la estructura soporte;
2. la acción del viento sobre el generador, por zonas, con las presiones y succiones de diseño;
3. la carga de nieve, las condiciones del suelo, la corrosión y las fundaciones;
4. las verificaciones de la capacidad del módulo y de los soportes, y los criterios de montaje mecánico.

# 2. Normativa y documentación asociada

Los reglamentos aplicados son los del país del emplazamiento, según se citan en cada sección y en las referencias. Las cargas de ensayo del módulo se toman de su certificación IEC 61215.

# 3. Datos de entrada cerrados

| **Parámetro de entrada** | **Origen** | **Valor adoptado** |
|---|---|---|
| Inclinación y acimut del plano ($\beta$ / $\gamma$) | FV-MC-01 | @@SR_TILT@@° / @@SR_AZIMUTH@@° |
| Altitud del emplazamiento ($z$) | FV-MC-01 | @@SR_ALTITUDE@@ m |
| Módulo seleccionado | FV-MC-02 | @@MS_SELECTED_BRAND@@ @@MS_SELECTED_MODEL@@ |
| Cantidad de módulos y disposición | FV-MC-02 | @@MS_SELECTED_COUNT@@ u (@@MS_SELECTED_CONFIGURATION@@) |
| Dimensiones del módulo ($L \times B \times e$) | FV-MC-02 | @@MS_SELECTED_LENGTH@@ × @@MS_SELECTED_WIDTH@@ × @@MS_SELECTED_THICKNESS@@ mm |
| Peso unitario del módulo ($W_{mod}$) | FV-MC-02 | @@MS_SELECTED_WEIGHT@@ kg |
| Cargas de diseño del módulo, frontal / posterior | Bases de diseño | @@DB_DESIGN_LOAD_FRONT@@ Pa / @@DB_DESIGN_LOAD_REAR@@ Pa |

# 4. Estructura soporte y superficie receptora

| **Parámetro constructivo** | **Especificación** |
|---|---|
| Tipo de montaje | @@DB_MOUNTING_TYPE@@ |
| Superficie disponible (largo × ancho) | @@DB_AVAILABLE_LENGTH@@ m × @@DB_AVAILABLE_WIDTH@@ m |
| Separación entre módulos | @@DB_MODULE_GAP_MM@@ mm |
| Longitud máxima de un tramo de riel | @@DB_RAIL_SEGMENT_MAX@@ m |
| Junta de dilatación entre tramos | @@DB_EXPANSION_GAP_MM@@ mm |

# 5. Acción del viento

@@WA_DATA@@

@@WA_METHOD@@

@@WA_DEVELOPMENT@@

@@WA_RESULTS@@

@@WA_RECOMMENDATIONS@@

# 6. Nieve, fundaciones y condiciones del sitio

@@SL_DATA@@

@@SL_METHOD@@

@@SL_DEVELOPMENT@@

@@SL_RESULTS@@

# 7. Combinaciones de carga y verificación de la estructura soporte

Quedan abiertas hasta incorporar su método al harness, cada una con su reglamento y sus datos de catálogo como entradas: las combinaciones de estados límite de las cargas permanentes, de viento y de nieve; la flexión, el corte y la flecha de los perfiles soporte; la tracción en las grapas; la extracción de los anclajes; la estabilidad al vuelco y al deslizamiento de los lastres; y la sobrecarga sobre la cubierta existente. La memoria no puede emitirse como definitiva mientras lo estén.

# 8. Conclusiones y especificaciones de montaje mecánico

@@WA_CONCLUSIONS@@

@@SL_CONCLUSIONS@@

Criterios generales de montaje mecánico:

1. **Aislación galvánica.** Entre metales distintos (aluminio y acero) se intercalan juntas aislantes y se emplea tornillería inoxidable, según el fabricante de la estructura.
2. **Dilatación térmica.** Los perfiles continuos se cortan en tramos con la junta de dilatación indicada en la sección 4, respetando la continuidad de los strings eléctricos.
3. **Torque de apriete.** Los bulones y las grapas se ajustan con llave dinamométrica calibrada al par que indica el fabricante y cada unión se marca para su control visual.

# 9. Referencias

@@WA_REFERENCES@@

@@SL_REFERENCES@@

# Anexos

@@WA_ANNEXES@@
