La energía finalmente aprovechable por un sistema fotovoltaico no se obtiene directamente a partir de los datos climáticos disponibles.

En primer lugar debe caracterizarse el movimiento aparente del Sol respecto de la Tierra. Posteriormente se determina la energía disponible fuera de la atmósfera, se evalúa la energía que efectivamente atraviesa la atmósfera terrestre y finalmente se corrigen los resultados de acuerdo con la orientación e inclinación reales de los módulos fotovoltaicos.

## Secuencia general

La secuencia de cálculo adoptada es la siguiente:

![](./assets/solar_sequence.png)

::: {custom-style="Anexo"}
Figura @@FIG_SEQUENCE@@. Diagrama de secuencia para la determinación de la irradiación en el plano de captación.
:::

La secuencia anterior muestra la dependencia existente entre las variables empleadas durante el estudio.

Cada parámetro se obtiene a partir de los resultados anteriormente calculados hasta alcanzar finalmente la determinación de la irradiación total disponible sobre el plano de captación fotovoltaico.

## Variables empleadas

A lo largo de los cálculos desarrollados en los apartados siguientes se emplean diversas variables astronómicas, atmosféricas y geométricas.

Con el fin de facilitar la lectura del documento y la interpretación de las ecuaciones, se resumen a continuación los símbolos utilizados, su significado físico y las unidades correspondientes.

| **Símbolo** | **Descripción** | **Unidad** |
|----------|----------|----------|
| $\phi$ | Latitud geográfica | ° |
| $\beta$ | Inclinación de los módulos | ° |
| $A$ | Acimut del plano (desde el Norte hacia el Este) | ° |
| $\gamma$ | Acimut en convención Duffie–Beckman $(\gamma = A - 180^\circ$, cero hacia el sur, este negativo y oeste positivo$)$ | ° |
| $\gamma_s$ | Acimut solar, en la misma convención que $\gamma$ | ° |
| $n$ | Día medio mensual | - |
| $\delta$ | Declinación solar | ° |
| $\omega_{s}$ | Ángulo horario de puesta del sol | ° |
| $N$ | Duración teórica del día | h |
| $\bar{H}_{o}$ | Irradiación extraterrestre | kWh/m²·día |
| $\bar{H}$ | Irradiación horizontal global | kWh/m²·día |
| $\bar{K}_{T}$ | Índice de claridad atmosférico | - |
| $\bar{K}_{d}$ | Fracción difusa | - |
| $\bar{H}_{d}$ | Irradiación difusa | kWh/m²·día |
| $\bar{H}_{b}$ | Irradiación directa | kWh/m²·día |
| $\bar{R}_{b}$ | Factor geométrico | - |
| $\omega$ | Ángulo horario solar | ° |
| $\theta$ | Ángulo de incidencia solar sobre el plano | ° |
| $\theta_z$ | Ángulo cenital solar | ° |
| $r_t$ | Factor de distribución horaria de la irradiación global | 1/h |
| $r_d$ | Factor de distribución horaria de la irradiación difusa | 1/h |
| $I_b$ | Irradiancia directa horizontal horaria | kWh/m²·h |
| $n_N$, $n_E$ | Componentes horizontales (Norte y Este) del vector solar | - |
| $G_{sc}$ | Constante solar | kW/m² |
| $\bar R$ | Factor global de transposición | - |
| $\bar{H}_{T}$ | Irradiación sobre plano inclinado | kWh/m²·día |
| $\bar{H}_{bn}$ | Irradiación directa normal | kWh/m²·día |
| $\rho$ | Albedo del terreno | - |
| $d_m$ | Días del mes | d |
| $\alpha_s$ | Altura solar | ° |
| $a$, $b$ | Coeficientes de la correlación de Collares-Pereira y Rabl | - |
| $P$ | Aprovechamiento relativo respecto del óptimo teórico | % |
| $\bar{H}_{T,opt}$ | Irradiación sobre el plano del óptimo teórico | kWh/m²·día |
| $b_0$ | Coeficiente del modelo ASHRAE de ángulo de incidencia | - |
| $L_{loc}$, $L_{ref}$ | Longitud del sitio y del meridiano estándar | ° |
| $E_t$ | Ecuación del tiempo | min |

## Modelos matemáticos adoptados

El procedimiento de cálculo desarrollado en la presente memoria combina modelos astronómicos, meteorológicos y geométricos ampliamente aceptados en la literatura especializada.

Cada formulación se emplea para una etapa específica del cálculo, según se resume a continuación.

| **Modelo** | **Aplicación en la presente memoria** |
|-----------|-----------|
| **Klein (1977)** | Determinación de los días medios representativos de cada mes. |
| **Cooper (1969)** | Cálculo de la declinación solar. |
| **@@CLAUSE_MODEL_SOURCE_LABEL@@** | Obtención de la irradiación global horizontal media mensual. |
| **Collares-Pereira y Rabl (1979)** | Determinación de la fracción difusa y de la distribución horaria de la irradiación global. |
| **Liu y Jordan (1963)** | Descomposición difusa y modelo isotrópico de transposición al plano inclinado. |
| **Integración horaria propia** | Determinación del factor geométrico de transposición para cualquier acimut. |

Cada uno de los modelos anteriores ha sido ampliamente validado en la bibliografía especializada y constituye parte de las metodologías tradicionalmente utilizadas en ingeniería fotovoltaica.
