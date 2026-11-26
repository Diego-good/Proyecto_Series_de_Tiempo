# 📝 BITÁCORA DE DESARROLLO - PROYECTO DE SERIES DE TIEMPO

---

## 🗓️ Cronología de Actividades

### 🟢 Fase 1: Obtención y Limpieza de Datos
- **Fecha:** [Fecha]
- **Actividad:** Se cargó el archivo `bolivia_clima_daily_2006_2026.csv`. Se detectó un problema de escala en los valores numéricos (venían multiplicados por un factor de 10 millones). Se aplicó la corrección correspondiente para obtener los grados Celsius reales.
- **Herramientas:** `readr`, `dplyr`, `lubridate` (R).
- **Decisión Técnica:** Agrupar los datos diarios a nivel mensual (promedio para temperatura, suma para precipitación) para crear la serie de tiempo con frecuencia 12.

### 🟢 Fase 2: Análisis Exploratorio (EDA)
- **Fecha:** [Fecha]
- **Actividad:** Se creó el objeto de serie temporal (`ts`) y se generaron los gráficos de línea y la descomposición STL.
- **Hallazgos:** Se identificó una estacionalidad anual muy marcada (inviernos fríos entre mayo y septiembre) y una tendencia general estable con ligeras variaciones.
- **Herramientas:** `forecast`, `ggplot2` (R).

### 🟢 Fase 3: Entrenamiento de Modelos
- **Fecha:** [Fecha]
- **Actividad:** Se dividió el dataset en entrenamiento (2006-2024) y prueba (2025-2026). Se implementaron tres modelos de pronóstico.
- **Resultados:**
  
  | Modelo | RMSE (°C) | MAE (°C) |
  | :--- | :--- | :--- |
  | Holt-Winters | 1.3357 | 1.1020 |
  | **ARIMA** | **0.9823** | **0.8128** |
  | Prophet | 1.3313 | 1.1271 |

- **Decisión Técnica:** Se seleccionó el modelo **ARIMA** como ganador por presentar el menor error (RMSE = 0.98 °C).

### 🟢 Fase 4: Pronóstico Final
- **Fecha:** [Fecha]
- **Actividad:** Se entrenó el modelo ARIMA con el 100% de los datos históricos para predecir los próximos 12 meses (2026-2027).
- **Resultado:** Se generó un pronóstico con intervalos de confianza al 95%, que será visualizado en el dashboard.

### 🟢 Fase 5: Desarrollo del Dashboard
- **Fecha:** [Fecha]
- **Actividad:** Se desarrolló una interfaz interactiva en Python usando Streamlit. Se implementó un diseño oscuro con tarjetas KPI y pestañas para cada sección del proyecto.
- **Despliegue:** El dashboard fue subido a Streamlit Cloud para su acceso público.

---

## ⚙️ Resumen Técnico del Experimento
- **Mejor Modelo:** ARIMA
- **RMSE del Ganador:** 0.98 °C (el error promedio es menor a 1 grado)
- **Variables Utilizadas:** Temperatura Media, Temperatura Máxima y Temperatura Mínima.
- **Frecuencia:** Mensual (12 observaciones por año).

## 🎯 Conclusión de la Bitácora
El proyecto permitió aplicar un flujo completo de Minería de Datos: desde la limpieza de datos crudos hasta el despliegue de un modelo predictivo en producción. La bitácora documenta cada decisión técnica y los resultados obtenidos en cada fase.