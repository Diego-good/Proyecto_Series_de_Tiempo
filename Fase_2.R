# ==========================================
# PASO 2: ANÁLISIS EXPLORATORIO Y GRÁFICOS
# ==========================================

# 1. Crear el objeto de serie temporal (frecuencia mensual = 12)
temp_ts <- ts(datos_mensuales$temp_media_mensual, 
              start = c(2006, 1), 
              frequency = 12)

# 2. Gráfico de la serie completa
grafico_serie <- ggplot(datos_mensuales, aes(x = fecha, y = temp_media_mensual)) +
  geom_line(color = "#2c3e50", size = 0.8) +
  labs(
    title = "Temperatura Media Mensual en Bolivia (2006-2026)",
    subtitle = "Serie de tiempo construida a partir de datos diarios de Open-Meteo",
    x = "Año",
    y = "Temperatura (°C)",
    caption = "Fuente: Open-Meteo (ERA5)"
  ) +
  theme_minimal() +
  theme(
    plot.title = element_text(face = "bold", size = 14),
    plot.subtitle = element_text(size = 10, color = "gray40")
  )

print(grafico_serie)

# 3. Descomposición STL (como en clase)
descomposicion <- stl(temp_ts, s.window = "periodic")
plot(descomposicion, main = "Descomposición de la Serie de Temperatura")

# 4. Guardar el gráfico de la serie (para el informe)
ggsave("grafico_serie_temperatura.png", grafico_serie, width = 10, height = 5, dpi = 300)