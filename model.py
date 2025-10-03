"""
Modelo de Machine Learning para predecir ganadores de peleas UFC
Autor: Álvaro Manzo
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import joblib
from typing import Dict, Tuple, Optional
from utils import crear_features_comparativas, calcular_estadisticas_peleador

class UFCPredictor:
    def __init__(self, modelo_tipo='random_forest'):
        """
        Inicializa el predictor UFC
        modelo_tipo: 'random_forest' o 'logistic_regression'
        """
        self.modelo_tipo = modelo_tipo
        self.modelo = None
        self.scaler = StandardScaler()
        self.entrenado = False
        self.features_names = [
            'diff_altura', 'diff_alcance', 'diff_edad',
            'diff_peleas_totales', 'diff_victorias',
            'diff_porcentaje_victorias', 'diff_porcentaje_ko', 'diff_porcentaje_sumision',
            'ratio_altura', 'ratio_alcance', 'ratio_peleas', 'ratio_victorias',
            'norm_porcentaje_victorias_1', 'norm_porcentaje_victorias_2',
            'norm_peleas_totales_1', 'norm_peleas_totales_2'
        ]
        
        # Configurar modelo
        if modelo_tipo == 'random_forest':
            self.modelo = RandomForestClassifier(
                n_estimators=50,  # Reducido para menor uso de memoria
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=1  # Un solo core para evitar problemas
            )
        else:
            self.modelo = LogisticRegression(
                random_state=42,
                max_iter=1000,
                solver='liblinear'  # Más eficiente para datasets pequeños
            )
    
    def generar_datos_entrenamiento_sinteticos(self, n_samples=1000) -> Tuple[np.array, np.array]:
        """
        Genera datos sintéticos realistas para entrenar el modelo
        Basado en estadísticas reales de UFC
        """
        print(f"Generando {n_samples} ejemplos sintéticos para entrenamiento...")
        
        X = []
        y = []
        
        np.random.seed(42)
        
        for _ in range(n_samples):
            # Generar estadísticas realistas para peleador 1
            peleador1 = self._generar_peleador_sintetico()
            
            # Generar estadísticas realistas para peleador 2
            peleador2 = self._generar_peleador_sintetico()
            
            # Crear features comparativas
            features = crear_features_comparativas(peleador1, peleador2)
            
            # Determinar ganador basado en lógica realista
            ganador = self._determinar_ganador_logico(peleador1, peleador2)
            
            X.append(features.flatten())
            y.append(ganador)
        
        return np.array(X), np.array(y)
    
    def _generar_peleador_sintetico(self) -> Dict:
        """
        Genera estadísticas sintéticas realistas de un peleador
        """
        # Peleas totales (distribución realista)
        peleas_totales = max(1, int(np.random.exponential(8)))
        peleas_totales = min(peleas_totales, 40)  # Máximo realista
        
        # Victorias (60-90% de las peleas para peleadores activos)
        porcentaje_victorias = np.random.uniform(0.5, 0.95)
        victorias = int(peleas_totales * porcentaje_victorias)
        derrotas = peleas_totales - victorias
        
        # KOs y sumisiones
        kos = int(victorias * np.random.uniform(0.0, 0.8))  # 0-80% de victorias por KO
        sumisiones = int(victorias * np.random.uniform(0.0, 0.5))  # 0-50% por sumisión
        
        # Limitar para que no excedan las victorias
        total_finalizaciones = kos + sumisiones
        if total_finalizaciones > victorias:
            factor = victorias / total_finalizaciones
            kos = int(kos * factor)
            sumisiones = int(sumisiones * factor)
        
        return {
            'record': f"{victorias}-{derrotas}-0",
            'altura': f"{np.random.randint(5, 7)}' {np.random.randint(0, 12)}\"",  # 5'0" a 6'11"
            'alcance': f"{np.random.randint(65, 85)}\"",  # 65" a 85"
            'edad': np.random.randint(20, 40),
            'kos': kos,
            'sumisiones': sumisiones
        }
    
    def _determinar_ganador_logico(self, peleador1: Dict, peleador2: Dict) -> int:
        """
        Determina el ganador basado en lógica realista de UFC
        0 = peleador1 gana, 1 = peleador2 gana
        """
        stats1 = calcular_estadisticas_peleador(peleador1)
        stats2 = calcular_estadisticas_peleador(peleador2)
        
        puntuacion1 = 0
        puntuacion2 = 0
        
        # Factor experiencia (30% del peso)
        if stats1['peleas_totales'] > stats2['peleas_totales']:
            puntuacion1 += 3
        elif stats2['peleas_totales'] > stats1['peleas_totales']:
            puntuacion2 += 3
        
        # Factor porcentaje de victorias (40% del peso)
        if stats1['porcentaje_victorias'] > stats2['porcentaje_victorias']:
            puntuacion1 += 4
        elif stats2['porcentaje_victorias'] > stats1['porcentaje_victorias']:
            puntuacion2 += 4
        
        # Factor físico - alcance (15% del peso)
        if stats1['alcance_cm'] > stats2['alcance_cm']:
            puntuacion1 += 1.5
        elif stats2['alcance_cm'] > stats1['alcance_cm']:
            puntuacion2 += 1.5
        
        # Factor poder de finalización (15% del peso)
        poder_final1 = stats1['porcentaje_ko'] + stats1['porcentaje_sumision']
        poder_final2 = stats2['porcentaje_ko'] + stats2['porcentaje_sumision']
        
        if poder_final1 > poder_final2:
            puntuacion1 += 1.5
        elif poder_final2 > poder_final1:
            puntuacion2 += 1.5
        
        # Añadir algo de aleatoriedad (10%)
        ruido = np.random.uniform(-1, 1)
        puntuacion1 += ruido
        
        return 0 if puntuacion1 > puntuacion2 else 1
    
    def entrenar_modelo(self, usar_datos_sinteticos=True, n_samples=1000):
        """
        Entrena el modelo de predicción
        """
        print(f"Entrenando modelo {self.modelo_tipo}...")
        
        if usar_datos_sinteticos:
            X, y = self.generar_datos_entrenamiento_sinteticos(n_samples)
        else:
            # TODO: Implementar carga de datos reales si están disponibles
            print("Datos reales no implementados aún. Usando datos sintéticos.")
            X, y = self.generar_datos_entrenamiento_sinteticos(n_samples)
        
        # Dividir en entrenamiento y prueba
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Normalizar features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Entrenar modelo
        self.modelo.fit(X_train_scaled, y_train)
        
        # Evaluar modelo
        y_pred = self.modelo.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Precisión del modelo: {accuracy:.3f}")
        
        # Validación cruzada
        cv_scores = cross_val_score(self.modelo, X_train_scaled, y_train, cv=5)
        print(f"Precisión promedio (CV): {cv_scores.mean():.3f} (+/- {cv_scores.std() * 2:.3f})")
        
        # Mostrar importancia de características (si es Random Forest)
        if self.modelo_tipo == 'random_forest':
            importances = self.modelo.feature_importances_
            feature_importance = list(zip(self.features_names, importances))
            feature_importance.sort(key=lambda x: x[1], reverse=True)
            
            print("\nImportancia de características:")
            for feature, importance in feature_importance[:5]:
                print(f"  {feature}: {importance:.3f}")
        
        self.entrenado = True
        print("Modelo entrenado exitosamente!")
    
    def predecir(self, peleador1: Dict, peleador2: Dict) -> Tuple[float, float]:
        """
        Predice las probabilidades de victoria para cada peleador
        Retorna: (probabilidad_peleador1, probabilidad_peleador2)
        """
        if not self.entrenado:
            raise ValueError("El modelo debe ser entrenado primero")
        
        # Crear features
        features = crear_features_comparativas(peleador1, peleador2)
        
        # Normalizar
        features_scaled = self.scaler.transform(features)
        
        # Predecir probabilidades
        probabilidades = self.modelo.predict_proba(features_scaled)[0]
        
        # probabilidades[0] = probabilidad de que gane peleador1 (clase 0)
        # probabilidades[1] = probabilidad de que gane peleador2 (clase 1)
        
        return float(probabilidades[0]), float(probabilidades[1])
    
    def guardar_modelo(self, archivo='model.pkl'):
        """
        Guarda el modelo entrenado
        """
        if not self.entrenado:
            raise ValueError("No hay modelo entrenado para guardar")
        
        modelo_data = {
            'modelo': self.modelo,
            'scaler': self.scaler,
            'modelo_tipo': self.modelo_tipo,
            'features_names': self.features_names
        }
        
        joblib.dump(modelo_data, archivo)
        print(f"Modelo guardado en {archivo}")
    
    def cargar_modelo(self, archivo='model.pkl'):
        """
        Carga un modelo previamente entrenado
        """
        try:
            modelo_data = joblib.load(archivo)
            
            self.modelo = modelo_data['modelo']
            self.scaler = modelo_data['scaler']
            self.modelo_tipo = modelo_data['modelo_tipo']
            self.features_names = modelo_data['features_names']
            self.entrenado = True
            
            print(f"Modelo cargado desde {archivo}")
            return True
        
        except FileNotFoundError:
            print(f"Archivo {archivo} no encontrado")
            return False
        except Exception as e:
            print(f"Error cargando modelo: {e}")
            return False

def crear_y_entrenar_modelo(modelo_tipo='random_forest', n_samples=1000):
    """
    Función de conveniencia para crear y entrenar un modelo
    """
    predictor = UFCPredictor(modelo_tipo=modelo_tipo)
    predictor.entrenar_modelo(usar_datos_sinteticos=True, n_samples=n_samples)
    predictor.guardar_modelo()
    
    return predictor

if __name__ == "__main__":
    # Entrenar modelo con datos sintéticos
    print("=== Creando y entrenando modelo UFC Predictor ===")
    
    # Probar ambos tipos de modelo
    for tipo in ['random_forest', 'logistic_regression']:
        print(f"\n--- Entrenando {tipo} ---")
        predictor = crear_y_entrenar_modelo(tipo, n_samples=1500)
        
        # Guardar con nombre específico
        predictor.guardar_modelo(f'model_{tipo}.pkl')
    
    print("\n¡Entrenamiento completado!")
