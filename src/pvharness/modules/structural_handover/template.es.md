# Objeto

Esta hoja es un documento interno para el ingeniero estructural. Reúne los datos del generador fotovoltaico que se agrega a la estructura, los supuestos con los que trabajó la ingeniería fotovoltaica y las consultas que quedan abiertas.

La ingeniería fotovoltaica no verifica la estructura ni realiza cálculos estructurales. Los únicos datos cerrados de esta hoja son los propios del generador fotovoltaico. Todo lo referido a la estructura, a sus apoyos, a los rieles y a sus fijaciones son supuestos de trabajo que el ingeniero estructural deberá verificar, corregir o reemplazar.

# Datos cerrados del generador fotovoltaico

| **Dato** | **Valor** | **Fuente** |
|---|---|---|
| Cantidad de módulos | @@N@@ unidades en @@ROWS@@ fila(s), en posición @@ORIENTATION@@ | FV-MC-02 |
| Módulo de cálculo | @@MODULE@@, @@POWER@@ Wp, @@TECHNOLOGY@@ | FV-MC-02 |
| Dimensiones del módulo | @@DIMENSIONS@@ mm | Hoja de datos del fabricante |
| Peso del módulo | @@WEIGHT@@ kg por módulo, @@TOTAL_WEIGHT@@ kg los @@N@@ módulos, sin rieles ni fijaciones | Hoja de datos del fabricante |
| Carga de ensayo del módulo | @@FRONT@@ Pa frontal y @@REAR@@ Pa posterior, con las zonas de fijación del manual de instalación del fabricante | @@TEST_SOURCE@@ |
| Inclinación y acimut | @@TILT@@° y @@AZIMUTH@@° respecto del Norte | FV-MC-01 |
| Geometría del plano | Diferencia de altura entre el borde alto y el bajo de @@RISE@@ m y proyección horizontal de @@PROJECTION@@ m | FV-MC-02 |
| Paso entre módulos y longitud ocupada | @@PITCH@@ m y @@LENGTH@@ m | FV-MC-01 |
@@TABLE_EXTRA_ROWS@@

# Supuestos de trabajo a verificar

Los siguientes valores se usaron para dibujar la propuesta y estimar cantidades. No son datos de proyecto estructural y no están verificados.

@@TABLE_ASSUMPTIONS@@

# Consultas abiertas

@@QUESTIONS@@

# Verificaciones a cargo del ingeniero estructural

1. Relevar la estructura existente y sus bases.
2. Definir las cargas de diseño, incluidas las permanentes, las sobrecargas de mantenimiento y el viento sobre el plano inclinado en presión y en succión, según la normativa vigente.
3. Verificar la estructura y sus bases con el generador fotovoltaico y los elementos de acceso y seguridad que se agregan.
4. Definir el sistema de apoyo de los módulos, los rieles, las juntas de dilatación, los soportes, las fijaciones y la tornillería, respetando las zonas de fijación del manual del módulo.
5. Definir los refuerzos y el arriostramiento que resulten necesarios.
6. Emitir el plano de montaje estructural y la memoria de cálculo firmada por profesional habilitado.

# Información que se deberá devolver a la ingeniería fotovoltaica

- Inclinación y ubicación definitivas de los módulos, si difieren de las de esta hoja.
- Separación y posición de los rieles, y zonas de fijación adoptadas.
- Cualquier cambio de recorrido de las canalizaciones o de la ubicación de los inversores.
- Validación o rechazo por escrito de la propuesta.

# Observaciones

@@REMARKS@@
- No se deberá iniciar el montaje de los módulos sin la verificación estructural aprobada.
