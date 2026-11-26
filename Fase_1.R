# 1. Cargar librerías
library(readr)
library(dplyr)
library(lubridate)
library(ggplot2)

# 2. Leer los datos
datos_raw <- read_csv("D:/Downloads/clima/bolivia_clima_daily_2006_2026.csv")

# 3. Limpieza y selección (¡Sin multiplicar nada!)
datos_limpios <- datos_raw %>%
  mutate(
    date = as.Date(date)
  ) %>%
  select(date, temperature_2m_mean, temperature_2m_max, temperature_2m_min, precipitation_sum) %>%
  # Renombrar para mayor claridad
  rename(
    temp_mean = temperature_2m_mean,
    temp_max = temperature_2m_max,
    temp_min = temperature_2m_min
  )

# 4. Quitar datos del futuro
datos_limpios <- datos_limpios %>%
  filter(date <= Sys.Date())

# 5. Agrupar a nivel mensual
datos_mensuales <- datos_limpios %>%
  mutate(anio = year(date), mes = month(date)) %>%
  group_by(anio, mes) %>%
  summarise(
    temp_media_mensual = mean(temp_mean, na.rm = TRUE),
    temp_max_mensual = mean(temp_max, na.rm = TRUE),
    temp_min_mensual = mean(temp_min, na.rm = TRUE),
    precip_total_mensual = sum(precipitation_sum, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  mutate(
    fecha = make_date(year = anio, month = mes, day = 1),
    # Redondear a 2 decimales para que se vea bonito en las tablas
    temp_media_mensual = round(temp_media_mensual, 2),
    temp_max_mensual = round(temp_max_mensual, 2),
    temp_min_mensual = round(temp_min_mensual, 2)
  ) %>%
  select(fecha, temp_media_mensual, temp_max_mensual, temp_min_mensual, precip_total_mensual)

# 6. Ver los resultados (Ahora sí deberían ser valores como 23.24)
head(datos_mensuales)

# 7. Guardar el archivo definitivo
write_csv(datos_mensuales, "datos_limpios_mensuales.csv")