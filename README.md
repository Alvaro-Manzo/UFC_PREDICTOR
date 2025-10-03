# UFC Predictor 🥊

**Autor:** Álvaro Manzo

Predictor de peleas de UFC que utiliza Machine Learning y datos reales obtenidos mediante web scraping avanzado desde ufcstats.com para predecir quién ganará una pelea. Con búsqueda inteligente que encuentra **cualquier peleador de UFC** automáticamente.

## 🚀 Características

- **🤖 Scraper Inteligente**: Encuentra **cualquier peleador de UFC** automáticamente
- **🔍 Búsqueda Avanzada**: Reconoce apodos, variaciones de nombres y búsqueda exhaustiva
- **📊 Machine Learning**: Utiliza Random Forest y Logistic Regression
- **⚡ Sin Base de Datos**: Scraping directo sin usar espacio en disco
- **🎮 Interfaz Interactiva**: Fácil de usar desde la terminal
- **📈 Predicciones Detalladas**: Muestra probabilidades y análisis visual
- **🛡️ Manejo Robusto**: Reintentos automáticos y múltiples estrategias de búsqueda

## 📁 Estructura del Proyecto

```
UFC_PREDICTOR/
├── main.py              # Archivo principal - interfaz de usuario
├── scraper.py           # Web scraping desde ufcstats.com
├── model.py             # Modelo de Machine Learning
├── utils.py             # Funciones auxiliares
├── requirements.txt     # Dependencias
├── fighters.csv         # Base de datos local (se crea automáticamente)
└── model.pkl           # Modelo entrenado (se crea automáticamente)
```

## 🛠️ Instalación

1. **Clona o descarga el proyecto**
2. **Navega al directorio del proyecto:**
   ```bash
   cd UFC_PREDICTOR
   ```

3. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Uso

**Ejecutar el predictor:**
```bash
python main.py
```

**El programa te pedirá:**
1. Nombre del Peleador 1
2. Nombre del Peleador 2
3. Mostrará las estadísticas de ambos peleadores
4. Realizará la predicción con probabilidades

**Ejemplo de salida:**
```
🥊 PREDICCIÓN DE PELEA UFC 🥊
============================================================

🏆 FAVORITO:
   Conor McGregor
   Probabilidad de ganar: 67.3%

🎯 UNDERDOG:
   Dustin Poirier
   Probabilidad de ganar: 32.7%

📊 PROBABILIDADES:
   Conor McGregor  ███████████████████████████|█████████████ Dustin Poirier
   67.3%                                                32.7%

⚡ Nivel de confianza: ALTO
   Diferencia: 34.6 puntos porcentuales
```

## 📊 ¿Cómo Funciona?

### 1. **Web Scraping Inteligente**
- **Búsqueda por apodos**: Reconoce "The Notorious" → Conor McGregor
- **Búsqueda exhaustiva**: Si no encuentra, busca en todo el alfabeto
- **Variaciones de nombres**: Prueba diferentes formatos automáticamente
- **Extrae datos reales**: récord, altura, alcance, edad, KOs, sumisiones
- **Sin almacenamiento local**: Scraping directo para ahorrar espacio

### 2. **Procesamiento de Datos**
- Calcula estadísticas derivadas (porcentaje de victorias, experiencia, etc.)
- Crea características comparativas entre peleadores
- Normaliza los datos para el modelo

### 3. **Machine Learning**
- Usa Random Forest (por defecto) o Logistic Regression
- Se entrena con datos sintéticos realistas basados en patrones UFC
- Considera factores: experiencia, récord, físico, poder de finalización

### 4. **Variables del Modelo**
- **Diferencias físicas**: altura, alcance, edad
- **Experiencia**: peleas totales, victorias
- **Efectividad**: % victorias, % KO, % sumisiones
- **Ratios comparativos**: proporciones entre peleadores

## 🎛️ Configuración

### Cambiar tipo de modelo:
En `main.py`, línea 15:
```python
self.predictor = UFCPredictor(modelo_tipo='logistic_regression')  # o 'random_forest'
```

### Ajustar tamaño del conjunto de entrenamiento:
En `model.py`, función `crear_y_entrenar_modelo()`:
```python
predictor.entrenar_modelo(usar_datos_sinteticos=True, n_samples=2000)
```

## 📋 Dependencias

- **scikit-learn**: Machine Learning
- **pandas**: Manipulación de datos
- **numpy**: Operaciones numéricas
- **requests**: Web scraping HTTP
- **beautifulsoup4**: Parsing HTML
- **joblib**: Serialización del modelo
- **lxml**: Parser XML/HTML

## ⚠️ Consideraciones

- **🔄 Scraping Responsable**: Incluye pausas automáticas para no sobrecargar ufcstats.com
- **🌐 Conexión Requerida**: Necesita internet para obtener datos en tiempo real
- **🎓 Solo Educativo**: El modelo es para aprendizaje, no para apuestas reales
- **🔍 Encuentra Cualquier Peleador**: El sistema mejorado puede encontrar prácticamente cualquier peleador de UFC

## 🔍 Troubleshooting

### Error: "No se encontró peleador" (Muy raro con el nuevo sistema)
- El sistema ahora encuentra automáticamente prácticamente cualquier peleador
- Prueba con apodos: "The Notorious", "Bones", "The Eagle"
- Si aún falla, verifica que el peleador exista en ufcstats.com

### Error de conexión:
- Verifica tu conexión a internet
- ufcstats.com puede estar temporalmente inaccesible

### Modelo no se entrena:
- Asegúrate de tener suficiente memoria RAM
- Reduce `n_samples` en el entrenamiento

## 🤖 Ejemplos de Peleadores para Probar

- **Por nombres completos**: "Jon Jones", "Anderson Silva", "Islam Makhachev"
- **Por apodos**: "The Notorious", "Bones", "The Eagle", "Spider"
- **Actuales**: "Alex Pereira", "Ilia Topuria", "Sean O'Malley"
- **Cualquier peleador UFC**: El sistema encuentra automáticamente casi cualquier nombre

## 📈 Futuras Mejoras

- [ ] Integración con más fuentes de datos
- [ ] Predicción por categorías de peso
- [ ] Análisis de estilos de pelea
- [ ] Interfaz web
- [ ] Datos históricos de peleas reales

---

**Disclaimer**: Este proyecto es solo para fines educativos y de entretenimiento. No usar para apuestas reales.

**Autor**: Álvaro Manzo  
**Fecha**: Octubre 2025
