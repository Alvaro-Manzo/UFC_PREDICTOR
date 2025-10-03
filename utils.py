"""
Funciones auxiliares para el proyecto UFC Predictor
Autor: Álvaro Manzo
"""
import pandas as pd
import numpy as np
import re
from typing import Dict, Optional, Tuple

def limpiar_nombre(nombre: str) -> str:
    """
    Limpia y normaliza el nombre del peleador para búsquedas
    """
    if not nombre:
        return ""
    
    # Convertir a minúsculas y quitar espacios extra
    nombre = nombre.lower().strip()
    
    # Quitar caracteres especiales y números
    nombre = re.sub(r'[^a-z\s]', '', nombre)
    
    # Quitar espacios múltiples
    nombre = re.sub(r'\s+', ' ', nombre)
    
    return nombre.title()

def convertir_altura_cm(altura_str: str) -> float:
    """
    Convierte altura del formato "5' 9\"" a centímetros
    """
    if not altura_str or altura_str == "N/A":
        return 0.0
    
    try:
        # Buscar patrón "pies' pulgadas""
        match = re.match(r"(\d+)'\s*(\d+)?\"?", altura_str)
        if match:
            pies = int(match.group(1))
            pulgadas = int(match.group(2)) if match.group(2) else 0
            total_pulgadas = pies * 12 + pulgadas
            return round(total_pulgadas * 2.54, 2)
    except:
        pass
    
    return 0.0

def convertir_alcance_cm(alcance_str: str) -> float:
    """
    Convierte alcance de pulgadas a centímetros
    """
    if not alcance_str or alcance_str == "N/A":
        return 0.0
    
    try:
        # Extraer número de pulgadas
        match = re.search(r'(\d+\.?\d*)', alcance_str.replace('"', ''))
        if match:
            pulgadas = float(match.group(1))
            return round(pulgadas * 2.54, 2)
    except:
        pass
    
    return 0.0

def extraer_record(record_str: str) -> Tuple[int, int, int]:
    """
    Extrae victorias, derrotas y empates del record "W-L-D"
    """
    if not record_str:
        return 0, 0, 0
    
    try:
        # Buscar patrón W-L-D
        match = re.match(r'(\d+)-(\d+)(?:-(\d+))?', record_str)
        if match:
            victorias = int(match.group(1))
            derrotas = int(match.group(2))
            empates = int(match.group(3)) if match.group(3) else 0
            return victorias, derrotas, empates
    except:
        pass
    
    return 0, 0, 0

def calcular_estadisticas_peleador(datos: Dict) -> Dict:
    """
    Calcula estadísticas derivadas de los datos del peleador
    """
    victorias, derrotas, empates = extraer_record(datos.get('record', '0-0-0'))
    peleas_totales = victorias + derrotas + empates
    
    estadisticas = {
        'victorias': victorias,
        'derrotas': derrotas,
        'empates': empates,
        'peleas_totales': peleas_totales,
        'porcentaje_victorias': round((victorias / max(peleas_totales, 1)) * 100, 2),
        'altura_cm': convertir_altura_cm(datos.get('altura', '')),
        'alcance_cm': convertir_alcance_cm(datos.get('alcance', '')),
        'edad': datos.get('edad', 0) or 0,
        'kos': datos.get('kos', 0) or 0,
        'sumisiones': datos.get('sumisiones', 0) or 0
    }
    
    # Calcular porcentajes de finalización
    if victorias > 0:
        estadisticas['porcentaje_ko'] = round((estadisticas['kos'] / victorias) * 100, 2)
        estadisticas['porcentaje_sumision'] = round((estadisticas['sumisiones'] / victorias) * 100, 2)
    else:
        estadisticas['porcentaje_ko'] = 0.0
        estadisticas['porcentaje_sumision'] = 0.0
    
    return estadisticas

def cargar_datos_peleadores(archivo_csv: str = 'fighters.csv') -> pd.DataFrame:
    """
    Carga los datos de peleadores desde el archivo CSV
    """
    try:
        df = pd.read_csv(archivo_csv)
        print(f"Cargados {len(df)} peleadores desde {archivo_csv}")
        return df
    except FileNotFoundError:
        print(f"Archivo {archivo_csv} no encontrado. Creando uno nuevo.")
        # Crear DataFrame vacío con las columnas necesarias
        columnas = ['nombre', 'record', 'altura', 'alcance', 'edad', 'kos', 'sumisiones', 'url']
        return pd.DataFrame(columns=columnas)
    except Exception as e:
        print(f"Error al cargar {archivo_csv}: {e}")
        return pd.DataFrame()

def guardar_datos_peleadores(df: pd.DataFrame, archivo_csv: str = 'fighters.csv'):
    """
    Guarda los datos de peleadores en el archivo CSV eliminando duplicados
    """
    try:
        # Eliminar duplicados por nombre (manteniendo el más reciente)
        df_sin_duplicados = df.drop_duplicates(subset=['nombre'], keep='last')
        
        # Eliminar filas con nombres vacíos o inválidos
        df_limpio = df_sin_duplicados.dropna(subset=['nombre'])
        df_limpio = df_limpio[df_limpio['nombre'].str.strip() != '']
        
        df_limpio.to_csv(archivo_csv, index=False)
        print(f"💾 Datos guardados en {archivo_csv} ({len(df_limpio)} peleadores únicos)")
        
        duplicados_eliminados = len(df) - len(df_limpio)
        if duplicados_eliminados > 0:
            print(f"🗑️ Eliminados {duplicados_eliminados} duplicados")
            
    except Exception as e:
        print(f"❌ Error al guardar {archivo_csv}: {e}")

def buscar_peleador_csv(nombre: str, df: pd.DataFrame) -> Optional[Dict]:
    """
    Busca un peleador en el DataFrame por nombre
    """
    if df.empty:
        return None
    
    nombre_limpio = limpiar_nombre(nombre)
    
    # Búsqueda exacta
    mask = df['nombre'].str.lower() == nombre_limpio.lower()
    resultado = df[mask]
    
    if not resultado.empty:
        return resultado.iloc[0].to_dict()
    
    # Búsqueda parcial
    mask = df['nombre'].str.contains(nombre_limpio, case=False, na=False)
    resultado = df[mask]
    
    if not resultado.empty:
        return resultado.iloc[0].to_dict()
    
    return None

def crear_features_comparativas(peleador1: Dict, peleador2: Dict) -> np.array:
    """
    Crea las características comparativas entre dos peleadores para el modelo ML
    """
    stats1 = calcular_estadisticas_peleador(peleador1)
    stats2 = calcular_estadisticas_peleador(peleador2)
    
    # Características comparativas (diferencias y ratios)
    features = [
        # Diferencias físicas
        stats1['altura_cm'] - stats2['altura_cm'],
        stats1['alcance_cm'] - stats2['alcance_cm'],
        stats1['edad'] - stats2['edad'],
        
        # Diferencias de experiencia
        stats1['peleas_totales'] - stats2['peleas_totales'],
        stats1['victorias'] - stats2['victorias'],
        
        # Diferencias de porcentajes
        stats1['porcentaje_victorias'] - stats2['porcentaje_victorias'],
        stats1['porcentaje_ko'] - stats2['porcentaje_ko'],
        stats1['porcentaje_sumision'] - stats2['porcentaje_sumision'],
        
        # Ratios (evitar división por cero)
        stats1['altura_cm'] / max(stats2['altura_cm'], 1),
        stats1['alcance_cm'] / max(stats2['alcance_cm'], 1),
        stats1['peleas_totales'] / max(stats2['peleas_totales'], 1),
        stats1['victorias'] / max(stats2['victorias'], 1),
        
        # Estadísticas absolutas normalizadas
        min(stats1['porcentaje_victorias'], 100) / 100,
        min(stats2['porcentaje_victorias'], 100) / 100,
        min(stats1['peleas_totales'], 50) / 50,  # Normalizar a máximo 50 peleas
        min(stats2['peleas_totales'], 50) / 50
    ]
    
    return np.array(features).reshape(1, -1)

def imprimir_estadisticas_peleador(nombre: str, datos: Dict):
    """
    Imprime las estadísticas de un peleador de forma legible
    """
    stats = calcular_estadisticas_peleador(datos)
    
    print(f"\n=== Estadísticas de {nombre} ===")
    print(f"Récord: {datos.get('record', 'N/A')}")
    print(f"Altura: {datos.get('altura', 'N/A')} ({stats['altura_cm']} cm)")
    print(f"Alcance: {datos.get('alcance', 'N/A')} ({stats['alcance_cm']} cm)")
    print(f"Edad: {stats['edad']} años")
    print(f"Peleas totales: {stats['peleas_totales']}")
    print(f"Porcentaje de victorias: {stats['porcentaje_victorias']}%")
    print(f"KOs: {stats['kos']} ({stats['porcentaje_ko']}% de victorias)")
    print(f"Sumisiones: {stats['sumisiones']} ({stats['porcentaje_sumision']}% de victorias)")
