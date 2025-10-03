"""
UFC Predictor - Predictor de peleas de UFC usando Machine Learning
Autor: Álvaro Manzo

Este programa predice quién ganará una pelea de UFC basándose en estadísticas reales
obtenidas mediante web scraping desde ufcstats.com
USA : source .venv/bin/activate && python main.py PARA CORRERLO
"""
import os
import sys
from typing import Dict, Optional
from scraper import obtener_datos_peleador  
from model import UFCPredictor
from utils import imprimir_estadisticas_peleador, limpiar_nombre

class UFCPredictorApp:
    def __init__(self):
        self.predictor = UFCPredictor(modelo_tipo='random_forest')
        self.modelo_cargado = False
        
    def inicializar_modelo(self):
        """
        Inicializa el modelo de predicción
        """
        print("=== Inicializando UFC Predictor ===")
        print("Autor: Álvaro Manzo")
        print()
        
        # Intentar cargar modelo existente
        if os.path.exists('model.pkl'):
            print("Cargando modelo entrenado...")
            self.modelo_cargado = self.predictor.cargar_modelo('model.pkl')
        
        # Si no existe modelo o no se pudo cargar, entrenar uno nuevo
        if not self.modelo_cargado:
            print("No se encontró modelo entrenado. Entrenando nuevo modelo...")
            print("Esto puede tomar unos minutos...")
            
            try:
                self.predictor.entrenar_modelo(usar_datos_sinteticos=True, n_samples=1200)
                self.predictor.guardar_modelo()
                self.modelo_cargado = True
                print("¡Modelo entrenado y guardado exitosamente!")
            except Exception as e:
                print(f"Error entrenando modelo: {e}")
                return False
        
        return True
    
    def obtener_datos_peleadores(self, nombre1: str, nombre2: str) -> tuple:
        """
        Obtiene los datos de ambos peleadores
        """
        print(f"\n=== Obteniendo datos de los peleadores ===")
        
        # Obtener datos del peleador 1
        print(f"Buscando datos de {nombre1}...")
        datos_peleador1 = obtener_datos_peleador(nombre1)
        
        if not datos_peleador1:
            print(f"❌ No se encontraron datos para {nombre1}")
            return None, None
        
        # Obtener datos del peleador 2
        print(f"Buscando datos de {nombre2}...")
        datos_peleador2 = obtener_datos_peleador(nombre2)
        
        if not datos_peleador2:
            print(f"❌ No se encontraron datos para {nombre2}")
            return datos_peleador1, None
        
        return datos_peleador1, datos_peleador2
    
    def realizar_prediccion(self, datos_peleador1: Dict, datos_peleador2: Dict) -> Dict:
        """
        Realiza la predicción de la pelea
        """
        try:
            prob1, prob2 = self.predictor.predecir(datos_peleador1, datos_peleador2)
            
            return {
                'peleador1': {
                    'nombre': datos_peleador1.get('nombre', 'Peleador 1'),
                    'probabilidad': prob1 * 100
                },
                'peleador2': {
                    'nombre': datos_peleador2.get('nombre', 'Peleador 2'),
                    'probabilidad': prob2 * 100
                }
            }
        except Exception as e:
            print(f"Error realizando predicción: {e}")
            return None
    
    def mostrar_prediccion(self, prediccion: Dict):
        """
        Muestra el resultado de la predicción de forma atractiva
        """
        print("\n" + "="*60)
        print("🥊 PREDICCIÓN DE PELEA UFC 🥊")
        print("="*60)
        
        peleador1 = prediccion['peleador1']
        peleador2 = prediccion['peleador2']
        
        # Determinar favorito
        if peleador1['probabilidad'] > peleador2['probabilidad']:
            favorito = peleador1
            underdog = peleador2
        else:
            favorito = peleador2
            underdog = peleador1
        
        # Mostrar resultado
        print(f"\n🏆 FAVORITO:")
        print(f"   {favorito['nombre']}")
        print(f"   Probabilidad de ganar: {favorito['probabilidad']:.1f}%")
        
        print(f"\n🎯 UNDERDOG:")
        print(f"   {underdog['nombre']}")
        print(f"   Probabilidad de ganar: {underdog['probabilidad']:.1f}%")
        
        # Barra de probabilidad visual
        print(f"\n📊 PROBABILIDADES:")
        barra_longitud = 40
        pos_division = int((peleador1['probabilidad'] / 100) * barra_longitud)
        
        barra = "█" * pos_division + "|" + "█" * (barra_longitud - pos_division)
        print(f"   {peleador1['nombre'][:15]:<15} {barra} {peleador2['nombre'][:15]:>15}")
        print(f"   {peleador1['probabilidad']:.1f}%{' ' * (barra_longitud - 5)}{peleador2['probabilidad']:.1f}%")
        
        # Interpretación
        diferencia = abs(favorito['probabilidad'] - underdog['probabilidad'])
        if diferencia > 30:
            nivel = "MUY ALTO"
            emoji = "🔥"
        elif diferencia > 20:
            nivel = "ALTO"
            emoji = "⚡"
        elif diferencia > 10:
            nivel = "MODERADO"
            emoji = "⚖️"
        else:
            nivel = "BAJO"
            emoji = "🤔"
        
        print(f"\n{emoji} Nivel de confianza: {nivel}")
        print(f"   Diferencia: {diferencia:.1f} puntos porcentuales")
        
        print("\n" + "="*60)
    
    def ejecutar_prediccion_interactiva(self):
        """
        Ejecuta el programa de forma interactiva
        """
        print("\n¿Quién ganará la pelea? ¡Descubrámoslo!")
        print("-" * 50)
        
        while True:
            try:
                # Solicitar nombres de peleadores
                print("\nIngresa los nombres de los peleadores:")
                nombre1 = input("🥊 Peleador 1: ").strip()
                
                if not nombre1:
                    print("❌ Debes ingresar un nombre válido")
                    continue
                
                nombre2 = input("🥊 Peleador 2: ").strip()
                
                if not nombre2:
                    print("❌ Debes ingresar un nombre válido")
                    continue
                
                if nombre1.lower() == nombre2.lower():
                    print("❌ Los peleadores deben ser diferentes")
                    continue
                
                # Obtener datos
                datos1, datos2 = self.obtener_datos_peleadores(nombre1, nombre2)
                
                if not datos1:
                    print(f"❌ No se encontró información para '{nombre1}'")
                    print("Intenta con otro nombre o revisa la ortografía")
                    continue
                
                if not datos2:
                    print(f"❌ No se encontró información para '{nombre2}'")
                    print("Intenta con otro nombre o revisa la ortografía")
                    continue
                
                # Mostrar estadísticas de los peleadores
                imprimir_estadisticas_peleador(datos1.get('nombre', nombre1), datos1)
                imprimir_estadisticas_peleador(datos2.get('nombre', nombre2), datos2)
                
                # Realizar predicción
                print("\n🤖 Analizando datos y realizando predicción...")
                prediccion = self.realizar_prediccion(datos1, datos2)
                
                if prediccion:
                    self.mostrar_prediccion(prediccion)
                else:
                    print("❌ Error al realizar la predicción")
                
                # Preguntar si continuar
                print("\n¿Quieres analizar otra pelea?")
                continuar = input("Presiona Enter para continuar o 'q' para salir: ").strip().lower()
                
                if continuar == 'q':
                    break
                
            except KeyboardInterrupt:
                print("\n\n👋 ¡Gracias por usar UFC Predictor!")
                break
            except Exception as e:
                print(f"\n❌ Error inesperado: {e}")
                print("Intenta nuevamente...")
    
    def ejecutar(self):
        """
        Función principal del programa
        """
        try:
            # Inicializar modelo
            if not self.inicializar_modelo():
                print("❌ Error inicializando el modelo. Saliendo...")
                return
            
            print("\n✅ ¡UFC Predictor listo para usar!")
            
            # Ejecutar programa interactivo
            self.ejecutar_prediccion_interactiva()
            
        except Exception as e:
            print(f"❌ Error fatal: {e}")
        finally:
            print("\n👋 ¡Gracias por usar UFC Predictor!")
            print("Creado por Álvaro Manzo")

def main():
    """
    Función principal
    """
    app = UFCPredictorApp()
    app.ejecutar()

if __name__ == "__main__":
    main()
