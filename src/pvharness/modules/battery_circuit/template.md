# Introducción

Este estudio dimensiona el circuito de continua del banco de baterías: corrientes, protección y conductor.

# Datos de diseño

| **Parámetro** | **Valor** |
|---|---|
| Tensión nominal / mínima del banco | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Potencia del inversor | @@INVERTER_KW@@ kW |
| Potencia pico del generador | @@KWP@@ kWp |
| Longitud del circuito | @@LENGTH@@ m |

# Metodología general de cálculo

La corriente de descarga se toma a la tensión mínima del banco y la del regulador a la nominal. La protección cubre la mayor de ambas con su margen, y el conductor debe admitir la protección y cumplir la caída de tensión.

$$ I_d = \frac{P_{inv}}{\eta \cdot V_{min}} \qquad I_c = \frac{P_{pv}}{V_n} \cdot k $$

# Desarrollo del cálculo

## Corrientes

| **Parámetro** | **Valor** |
|---|---|
| Corriente de descarga | @@DISCHARGE@@ A |
| Corriente del regulador de carga | @@CONTROLLER@@ A |

# Resultados

| **Parámetro** | **Valor** |
|---|---|
| Protección | @@PROTECTION@@ A |
| Conductor | @@SECTION@@ mm² (capacidad @@AMPACITY@@ A): @@RESULT@@ |
| Caída de tensión | @@DROP@@ % (límite @@LIMIT@@ %) |

# Conclusiones

Se adopta una protección de @@PROTECTION@@ A y un conductor de @@SECTION@@ mm². El resultado es preliminar: no se calculan el cortocircuito del banco ni la compatibilidad de los equipos.

# Referencias

- IEC 62548. *Photovoltaic (PV) arrays – Design requirements*.

# Anexos

## Anexo A - Información de entrada

| **Parámetro** | **Valor** |
|---|---|
| Tensión nominal / mínima del banco | @@VOLTAGE@@ / @@MIN_VOLTAGE@@ V |
| Potencia del inversor | @@INVERTER_KW@@ kW |
| Potencia pico del generador | @@KWP@@ kWp |
| Longitud del circuito | @@LENGTH@@ m |
