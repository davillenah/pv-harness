# Introducción

El presente estudio tiene por objeto definir el diseño eléctrico en corriente alterna del sistema fotovoltaico: los alimentadores que conectan los inversores con el tablero de la carga, las protecciones que garantizan la seguridad de las personas y de los equipos, la medición necesaria para evitar la inyección de energía a la red y la puesta a tierra.

La corriente alterna que entregan los inversores se incorpora a un tablero que ya alimenta a la carga principal (@@LOAD@@) y que recibe energía de la distribuidora. Por este motivo, el diseño debe resolver no solo el dimensionamiento de los conductores, sino también la coordinación con las protecciones existentes, el comportamiento ante fallas y el control del sentido del flujo de potencia.

El sistema opera con esquema de conexión a tierra @@EARTHING@@, lo que condiciona la protección contra contactos indirectos: en este esquema, la seguridad depende de los dispositivos diferenciales y del valor de la resistencia de puesta a tierra de las masas.

El resultado final del estudio es la definición de los alimentadores, las protecciones, la medición para la inyección cero y la puesta a tierra, que permiten conectar el generador de forma segura al tablero de la carga.

# Datos de diseño

Los datos de partida del diseño de alterna provienen de la selección de los inversores (memoria FV-MC-06), de la ubicación de los equipos y de las condiciones de la instalación existente informadas por el cliente.

| **Parámetro** | **Valor** |
|---|---|
| Sistema | @@GRID@@ |
| Inversores | @@UNITS@@ × @@POWER@@ kW, corriente nominal @@I_NOM@@ A y máxima @@I_MAX@@ A cada uno |
| Longitud del alimentador de cada inversor al tablero (máx.) | @@L@@ m |
| Conductor | @@CONDUCTOR@@ |
| Sección adoptada | @@SECTION@@ mm² @@SECTION_NOTE@@ |
| Resistencia a @@R_TEMP@@ °C | @@RESISTANCE@@ Ω/km |
| Capacidad de corriente (con factores de temperatura y agrupamiento) | @@AMPACITY@@ A |

# Metodología general de cálculo

El diseño de un alimentador de alterna se basa en la corriente que debe transportar, en las condiciones de instalación y en el comportamiento de las protecciones ante sobrecargas y cortocircuitos.

## Objetivo de la metodología

La metodología verifica que cada alimentador cumpla simultáneamente con la capacidad de corriente, la caída de tensión admisible y la coordinación con su protección, y define las medidas de seguridad propias del esquema TT.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![Secuencia de cálculo del diseño eléctrico de corriente alterna](./assets/ac_sequence.png){ width=100% }

::: {custom-style="Anexo"}
Figura 1. Secuencia de cálculo del diseño eléctrico de corriente alterna.
:::

Los resultados de cada etapa condicionan a las siguientes: la corriente de los inversores determina la protección, ésta el conductor y su caída de tensión, y el esquema TT define los dispositivos diferenciales y la puesta a tierra.

## Variables empleadas

| **Símbolo** | **Descripción** | **Unidad** |
|---|---|---|
| $I_b$ | Corriente de proyecto | A |
| $I_n$ | Corriente nominal de la protección | A |
| $I_z$ | Capacidad de corriente del conductor | A |
| $I_2$ | Corriente de funcionamiento convencional | A |
| $R$ | Resistencia del conductor a 90 °C | Ω/km |
| $L$ | Longitud del alimentador | m |
| $\Delta V$ | Caída de tensión | V, % |
| $R_A$ | Resistencia de puesta a tierra de las masas | Ω |
| $I_{\Delta n}$ | Corriente diferencial nominal | A |
| $I_{cc}$ | Corriente de cortocircuito presunta | kA |

## Modelos y criterios adoptados

| **Modelo / criterio** | **Aplicación** |
|---|---|
| AEA 90364 | Instalaciones eléctricas en inmuebles |
| AEA 90364-7-712 | Sistemas fotovoltaicos |
| IEC 60364-5-52 | Selección de canalizaciones y capacidad de corriente |
| IEC 60364-4-41 | Protección contra el choque eléctrico (esquema TT) |

El criterio de coordinación $I_b \leq I_n \leq I_z$ garantiza que el conductor quede protegido ante sobrecargas, y el límite de caída de tensión del @@DV_LIMIT@@ % asegura el rendimiento del sistema.

## Formulación de los cálculos

Corriente de proyecto $I_b$ = corriente máxima de alterna del inversor. Coordinación entre protección y conductor:

$$ I_b \leq I_n \leq I_z \qquad I_2 \leq 1{,}45\,I_z $$

@@DROP_TITLE@@:

$$ \Delta V = @@DROP_FACTOR@@\cdot I_b \cdot L \cdot R \qquad \Delta V\,[\%] = \frac{\Delta V}{@@LINE_VOLTAGE@@}\cdot 100 $$

## Alcance de la metodología

La presente memoria define el diseño de alterna entre los inversores y el tablero de la carga.

- la carga principal (@@LOAD@@);
- la acometida y la medición de la distribuidora;
- el dimensionamiento del banco de baterías;
- el lado de continua.

Los análisis anteriores se desarrollan en memorias complementarias específicas.

# Desarrollo del cálculo

## Alimentadores de los inversores

| **Verificación** | **Resultado** |
|---|---|
| Corriente de proyecto | @@I_MAX@@ A |
| Interruptor termomagnético @@POLES@@ adoptado | @@BREAKER@@ A, curva @@CURVE@@ |
| $I_b \leq I_n \leq I_z$ | @@I_MAX@@ ≤ @@BREAKER@@ ≤ @@AMPACITY@@ A: @@COORDINATION@@ |
| Caída de tensión (@@L@@ m) | @@DV_V@@ V = @@DV_PCT@@ % (límite @@DV_LIMIT@@ %): @@DROP_RESULT@@ |

Cada inversor tiene su propio alimentador, interruptor y seccionamiento en el tablero, de modo que puede aislarse sin afectar al otro.

![Caída de tensión del alimentador de @@SECTION@@ mm² con @@I_MAX@@ A según su longitud](./assets/feeder_voltage_drop.png){ width=75% }

::: {custom-style="Anexo"}
Figura 2. Caída de tensión del alimentador de @@SECTION@@ mm² con @@I_MAX@@ A según su longitud.
:::

@@FEEDER_COMMENT@@

## Conexión al tablero de la carga

@@BOARD_CONNECTION@@

![Esquema unifilar simplificado del sistema fotovoltaico sin inyección](./assets/ac_single_line.png){ width=100% }

::: {custom-style="Anexo"}
Figura 3. Esquema unifilar simplificado del sistema fotovoltaico sin inyección.
:::

> **Nota.** El banco de baterías figura en el esquema de manera indicativa: la instalación se prepara para recibirlo, pero no se incluye en esta etapa.

## Protección diferencial

En el esquema @@EARTHING@@ el diferencial es obligatorio: un dispositivo por inversor, de sensibilidad @@RCD_MA@@ mA y clase compatible con la corriente de fuga continua del equipo, según lo indique el fabricante (los inversores integran monitoreo de corriente residual).

## Cortocircuito

Se adopta una corriente de cortocircuito presunta de @@ICC@@ kA, igual al poder de corte del dispositivo de protección de cabecera del tablero (dato del cliente). Se trata de un valor adoptado como hipótesis conservadora y no de la corriente de cortocircuito disponible en el punto de conexión, que debe solicitarse a la distribuidora o calcularse con los datos de la acometida; si resultara mayor, deben revisarse los poderes de corte. Los interruptores de los inversores y el de generación se seleccionan con poder de corte no menor que @@ICC@@ kA. El aporte de los inversores es limitado (del orden de @@ICC_FACTOR@@ veces su corriente nominal) y no determina el poder de corte.

## Inyección cero

@@METERING@@

## Puesta a tierra

- Los conductores de protección de los inversores se conectan a la barra de puesta a tierra del tablero y a la malla existente, con sección mínima de @@SECTION@@ mm².
- La estructura metálica, los rieles y los marcos de los módulos se unen a la misma malla (ver FV-MC-07).
- El esquema de conexión a tierra es @@EARTHING@@. La protección contra contactos indirectos se realiza con los dispositivos diferenciales, por lo que la resistencia de la puesta a tierra de las masas debe cumplir R_A ≤ @@TOUCH_V@@ V / I_Δn = @@TOUCH_V@@ V / @@RCD_A@@ A = @@RA_MAX@@ Ω. Se mide y verifica la continuidad y la resistencia de puesta a tierra antes de la puesta en servicio.
- Descargadores de sobretensión tipo II en el tablero de generación.

## Tendido

Los alimentadores van en bandeja metálica desde los inversores a +@@INVERTER_HEIGHT@@ m hasta el tablero, separados de los conductores de continua, y con identificación de circuito en cada extremo.

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Alimentador por inversor | @@CORES@@ × @@SECTION@@ mm² Cu XLPE + PE @@SECTION@@ mm² |
| Protección por inversor | Interruptor @@POLES@@ @@BREAKER@@ A, curva @@CURVE@@ + diferencial |
| Caída de tensión máxima | @@DV_PCT@@ % |
| Medición | @@CT_COUNT@@ CT @@CT@@ A en la acometida |
| Protección contra inyección | Limitación del inversor + relé de potencia inversa |

# Conclusiones

@@CONCLUSION@@

# Referencias

- AEA 90364-7-712. *Sistemas de alimentación solar fotovoltaica*.
- AEA 90364-7-771. *Instalaciones eléctricas en viviendas, oficinas y locales*.
- IEC 60364-5-52. *Selección e instalación de canalizaciones*.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Sistema | @@GRID@@ |
| Esquema de puesta a tierra | @@EARTHING@@ |
| Inversores | @@UNITS@@ × @@POWER@@ kW, corriente nominal @@I_NOM@@ A y máxima @@I_MAX@@ A |
| Longitud del alimentador | @@L@@ m como máximo |
| Corriente de cortocircuito presunta | @@ICC@@ kA (hipótesis: poder de corte de la protección de cabecera; confirmar con la distribuidora) |
| Conductor | Cobre XLPE 0,6/1 kV, @@CORES@@ × @@SECTION@@ mm² + PE |
| Ubicación de los inversores | +@@INVERTER_HEIGHT@@ m sobre el nivel de piso terminado |

## Anexo B - Evidencia gráfica

### Esquema eléctrico

![Esquema unifilar simplificado del sistema fotovoltaico sin inyección](./assets/ac_single_line.png)

### Verificación de la caída de tensión

![Caída de tensión del alimentador de @@SECTION@@ mm² con @@I_MAX@@ A según su longitud](./assets/feeder_voltage_drop.png)

### Diagramas y esquemas de cálculo

![Secuencia de cálculo del diseño eléctrico de corriente alterna](./assets/ac_sequence.png)

## Anexo C - Trazabilidad de variables

| **Variable** | **Descripción** | **Unidad** |
|---|---|---|
| $I_b$ | Corriente de proyecto | A |
| $I_n$ | Corriente nominal de la protección | A |
| $I_z$ | Capacidad de corriente del conductor | A |
| $R$ | Resistencia del conductor | Ω/km |
| $L$ | Longitud del alimentador | m |
| $\Delta V$ | Caída de tensión | % |
| $R_A$ | Resistencia de puesta a tierra | Ω |
| $I_{\Delta n}$ | Corriente diferencial nominal | A |
