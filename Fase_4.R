# ==========================================
# PASO 4: EXPORTAR DATOS PARA EL DASHBOARD
# ==========================================

# 1. Guardar la serie histórica completa (ya la tenemos, pero la sobreescribimos por si acaso)
write_csv(datos_mensuales, "datos_historicos.csv")

# 2. Guardar los pronósticos del modelo ARIMA (el ganador)
# Vamos a pronosticar 12 meses hacia adelante (desde la última fecha real)
# Usaremos el modelo ARIMA entrenado con TODOS los datos
modelo_arima_final <- auto.arima(temp_ts) # Entrenado con todos los datos (2006-2026)
pronostico_final <- forecast(modelo_arima_final, h = 12)

# Crear un data frame con las fechas futuras y las predicciones
fechas_futuras <- seq(from = max(datos_mensuales$fecha) + months(1), 
                      by = "month", 
                      length.out = 12)

df_pronostico <- data.frame(
  fecha = fechas_futuras,
  prediccion = as.numeric(pronostico_final$mean),
  limite_inferior = as.numeric(pronostico_final$lower[,2]), # Intervalo de confianza 95%
  limite_superior = as.numeric(pronostico_final$upper[,2])
)

# Guardar las predicciones
write_csv(df_pronostico, "pronosticos_futuros.csv")

# 3. Guardar la tabla de métricas
write_csv(tabla_metricas, "metricas_modelos.csv")

cat("¡Archivos guardados exitosamente!\n")
cat("Archivos generados: datos_historicos.csv, pronosticos_futuros.csv, metricas_modelos.csv\n")