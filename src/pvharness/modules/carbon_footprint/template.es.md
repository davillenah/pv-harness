<!--
Optimicemos el documento una sección a la vez, siguiendo estos lineamientos:

- Enfoque único: Cada sección debe responder a una sola pregunta o cumplir una única función dentro del texto.
- Estilo y tono: Mantener una redacción técnica en tercera persona.
- Cohesión y recursos visuales: Incluir transiciones fluidas entre secciones e integrar de forma orgánica tablas, esquemas, figuras e imágenes.
- Legibilidad: Lograr una lectura natural y continua sin perder el rigor técnico.
- Formato de salida: Entregar el resultado en sintaxis Markdown listo para Zettlr, conservando intactos todos los marcadores, etiquetas y referencias originales.
-->



# Introducción

El presente documento estima la huella de carbono de la instalación fotovoltaica: las emisiones de gases de efecto invernadero incorporadas en la fabricación, el transporte y el montaje de sus componentes, comparadas con las que evita la energía que produce durante su vida útil. Es una estimación por factores, con el enfoque de ciclo de vida de las normas ISO 14040 e ISO 14044, y no reemplaza un análisis de ciclo de vida completo.

# Datos de diseño

| Parámetro | Valor |
|------------|---------|
| Emisiones incorporadas por kWp | @@PER_KWP@@ kg CO2e/kWp |
| Energía de toda la vida útil | @@LIFETIME@@ MWh |

# Metodología general de cálculo

Las emisiones de cada componente son su cantidad, tomada del diseño, por su factor de emisiones incorporadas, declarado con su fuente. La energía de cada año es la del primer año de la producción energética FV-MC-03, reducida por la degradación anual. Las emisiones evitadas son la energía por el factor de emisión de la red que desplaza, y el período de recuperación de carbono es el año en que las emisiones evitadas acumuladas igualan a las incorporadas.

# Desarrollo del cálculo

@@TABLE@@

# Resultados

La instalación incorpora @@EMBODIED@@ t CO2e, @@INTENSITY@@ g CO2e por cada kWh que produce en su vida útil. @@BALANCE@@

# Conclusiones

La huella de carbono depende de los factores de emisiones incorporadas, que varían con el origen de fabricación de los componentes; para una declaración ambiental se reemplazan por los de las declaraciones ambientales de producto de los equipos adquiridos.

# Referencias

- Producción energética FV-MC-03 e implantación de este proyecto.
- Factores de emisiones incorporadas y factor de la red según la fuente indicada.

# Anexos

## Anexo A - Información de entrada

Los factores de emisiones incorporadas son datos de entrada del proyecto, con su fuente.
