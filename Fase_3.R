# ==========================================
# PASO 3: MODELOS DE PRONÓSTICO
# ==========================================
library(forecast)
library(prophet)
#install.packages("forecast")

# 1. Definir el conjunto de entrenamiento y prueba
# Entrenamos con datos hasta 2024 (para probar con 2025 y 2026)
datos_train <- datos_mensuales %>%
  filter(fecha < as.Date("2025-01-01"))

datos_test <- datos_mensuales %>%
  filter(fecha >= as.Date("2025-01-01"))

# Crear serie de tiempo solo para entrenamiento
temp_ts_train <- ts(datos_train$temp_media_mensual, 
                    start = c(2006, 1), 
                    frequency = 12)

# ==========================================
# MODELO 1: HOLT-WINTERS
# ==========================================
modelo_hw <- HoltWinters(temp_ts_train)
pronostico_hw <- forecast(modelo_hw, h = nrow(datos_test))

# ==========================================
# MODELO 2: ARIMA (Automático)
# ==========================================
modelo_arima <- auto.arima(temp_ts_train)
pronostico_arima <- forecast(modelo_arima, h = nrow(datos_test))

# ==========================================
# MODELO 3: PROPHET (El modelo moderno)
# ==========================================
# Prophet necesita un data frame con columnas 'ds' (fecha) y 'y' (valor)
datos_prophet <- datos_train %>%
  select(ds = fecha, y = temp_media_mensual)

modelo_prophet <- prophet(datos_prophet, yearly.seasonality = TRUE, weekly.seasonality = FALSE, daily.seasonality = FALSE)

# Crear fechas futuras para predecir
futuro <- make_future_dataframe(modelo_prophet, periods = nrow(datos_test), freq = "month")
pronostico_prophet <- predict(modelo_prophet, futuro)

# Extraer solo las predicciones que corresponden al conjunto de prueba
pred_prophet <- tail(pronostico_prophet$yhat, nrow(datos_test))

# ==========================================
# EVALUACIÓN: MÉTRICAS (RMSE y MAE)
# ==========================================
# Función para calcular métricas
calcular_metricas <- function(real, prediccion) {
  rmse <- sqrt(mean((real - prediccion)^2, na.rm = TRUE))
  mae <- mean(abs(real - prediccion), na.rm = TRUE)
  return(c(RMSE = rmse, MAE = mae))
}

# Calcular métricas para cada modelo
metricas_hw <- calcular_metricas(datos_test$temp_media_mensual, pronostico_hw$mean)
metricas_arima <- calcular_metricas(datos_test$temp_media_mensual, pronostico_arima$mean)
metricas_prophet <- calcular_metricas(datos_test$temp_media_mensual, pred_prophet)

# Crear tabla comparativa
tabla_metricas <- data.frame(
  Modelo = c("Holt-Winters", "ARIMA", "Prophet"),
  RMSE = c(metricas_hw["RMSE"], metricas_arima["RMSE"], metricas_prophet["RMSE"]),
  MAE = c(metricas_hw["MAE"], metricas_arima["MAE"], metricas_prophet["MAE"])
)

print("Tabla de Métricas (menor es mejor):")
print(tabla_metricas)

# ==========================================
# GRÁFICO COMPARATIVO
# ==========================================
# Crear data frame con las predicciones para graficar
df_predicciones <- data.frame(
  fecha = rep(datos_test$fecha, 3),
  temperatura = c(as.numeric(pronostico_hw$mean), 
                  as.numeric(pronostico_arima$mean), 
                  pred_prophet),
  Modelo = rep(c("Holt-Winters", "ARIMA", "Prophet"), each = nrow(datos_test))
)

# Gráfico final
grafico_comparativo <- ggplot() +
  # Datos reales de prueba
  geom_line(data = datos_test, aes(x = fecha, y = temp_media_mensual, color = "Real"), size = 1) +
  # Predicciones
  geom_line(data = df_predicciones, aes(x = fecha, y = temperatura, color = Modelo), size = 1, linetype = "dashed") +
  labs(
    title = "Comparación de Modelos de Pronóstico (2025-2026)",
    subtitle = "Evaluación en el conjunto de prueba",
    x = "Fecha",
    y = "Temperatura (°C)",
    color = "Modelo"
  ) +
  theme_minimal() +
  theme(legend.position = "bottom")

print(grafico_comparativo)

# Guardar gráfico
ggsave("grafico_comparacion_modelos.png", grafico_comparativo, width = 10, height = 6, dpi = 300)