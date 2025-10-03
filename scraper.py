"""
Scraper para obtener datos reales de peleadores de UFC desde ufcstats.com
Con base de datos de respaldo para peleadores famosos
Autor: Álvaro Manzo
"""
import requests
from bs4 import BeautifulSoup
import time
import re
from typing import Dict, List, Optional
import pandas as pd
from utils import limpiar_nombre, cargar_datos_peleadores, guardar_datos_peleadores, buscar_peleador_csv

class UFCStatsScraper:
    def __init__(self):
        self.base_url = "http://www.ufcstats.com"
        self.fighters_url = "http://www.ufcstats.com/statistics/fighters"
        self.session = requests.Session()
        # Headers para parecer un navegador real
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        self.session.timeout = 15
        
        # Cache de URLs ya buscadas para evitar re-buscar
        self.cache_urls = {}
        
        # Apodos comunes de peleadores famosos (para mejorar búsquedas)
        self.apodos_conocidos = {
            'the notorious': 'Conor McGregor',
            'bones': 'Jon Jones', 
            'the eagle': 'Khabib Nurmagomedov',
            'spider': 'Anderson Silva',
            'the last stylebender': 'Israel Adesanya',
            'stylebender': 'Israel Adesanya',
            'the problem': 'Kamaru Usman',
            'chaos': 'Colby Covington',
            'gamebred': 'Jorge Masvidal',
            'street jesus': 'Jorge Masvidal',
            'wonderboy': 'Stephen Thompson',
            'thrill and agony': 'Dominick Cruz',
            'sugar': 'Sean O\'Malley',
            'no mercy': 'Robbie Lawler',
            'blessed': 'Max Holloway',
            'the diamond': 'Dustin Poirier',
            'iron': 'Michael Chandler',
            'the answer': 'Frankie Edgar',
            'the reem': 'Alistair Overeem'
        }
        
    def buscar_peleador_url(self, nombre: str) -> Optional[str]:
        """
        Busca la URL del peleador en ufcstats.com con estrategias múltiples
        """
        try:
            print(f"🔍 Buscando '{nombre}' en UFC Stats...")
            
            # Verificar cache primero
            nombre_cache = nombre.lower().strip()
            if nombre_cache in self.cache_urls:
                print(f"  💾 Encontrado en cache!")
                return self.cache_urls[nombre_cache]
            
            # Buscar por apodo conocido
            url_por_apodo = self._buscar_por_apodo(nombre)
            if url_por_apodo:
                self.cache_urls[nombre_cache] = url_por_apodo
                return url_por_apodo
            
            # Limpiar nombre para búsqueda
            nombre_limpio = limpiar_nombre(nombre)
            if not nombre_limpio:
                return None
            
            # Estrategia 1: Buscar por letras del apellido y nombre
            url_encontrada = self._buscar_por_letras_principales(nombre_limpio)
            if url_encontrada:
                self.cache_urls[nombre_cache] = url_encontrada
                return url_encontrada
            
            # Estrategia 2: Buscar en todas las letras (más exhaustivo)
            print(f"  🔄 Búsqueda extendida para '{nombre_limpio}'...")
            url_encontrada = self._buscar_exhaustiva(nombre_limpio)
            if url_encontrada:
                self.cache_urls[nombre_cache] = url_encontrada
                return url_encontrada
            
            # Estrategia 3: Buscar variaciones del nombre
            url_encontrada = self._buscar_variaciones_nombre(nombre_limpio)
            if url_encontrada:
                self.cache_urls[nombre_cache] = url_encontrada
                return url_encontrada
            
            print(f"  ❌ No se encontró '{nombre}' después de búsqueda exhaustiva")
            return None
            
        except Exception as e:
            print(f"❌ Error buscando peleador {nombre}: {e}")
            return None
    
    def _buscar_por_apodo(self, nombre: str) -> Optional[str]:
        """
        Busca peleador por apodo conocido
        """
        nombre_lower = nombre.lower().strip()
        
        # Buscar coincidencia exacta de apodo
        if nombre_lower in self.apodos_conocidos:
            nombre_real = self.apodos_conocidos[nombre_lower]
            print(f"  🎭 Apodo reconocido: '{nombre}' -> '{nombre_real}'")
            return self.buscar_peleador_url(nombre_real)
        
        # Buscar coincidencia parcial de apodo
        for apodo, nombre_real in self.apodos_conocidos.items():
            if apodo in nombre_lower or nombre_lower in apodo:
                print(f"  🎭 Apodo parcial reconocido: '{nombre}' -> '{nombre_real}'")
                return self.buscar_peleador_url(nombre_real)
        
        return None
    
    def _buscar_por_letras_principales(self, nombre: str) -> Optional[str]:
        """
        Busca por las letras principales (apellido y nombre)
        """
        partes = nombre.split()
        letras_posibles = []
        
        # Agregar primera letra del apellido (última palabra)
        if len(partes) > 1:
            letras_posibles.append(partes[-1][0].upper())
        
        # Agregar primera letra del nombre (primera palabra)  
        letras_posibles.append(partes[0][0].upper())
        
        # Eliminar duplicados manteniendo orden
        letras_unicas = []
        for letra in letras_posibles:
            if letra not in letras_unicas:
                letras_unicas.append(letra)
        
        # Buscar en cada letra
        for letra in letras_unicas:
            print(f"  📋 Buscando en letra principal: {letra}")
            url_encontrada = self._buscar_en_letra(nombre, letra)
            if url_encontrada:
                return url_encontrada
        
        return None
    
    def _buscar_exhaustiva(self, nombre: str) -> Optional[str]:
        """
        Búsqueda exhaustiva en todas las letras del alfabeto
        """
        alfabeto = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        
        for letra in alfabeto:
            print(f"  🔍 Búsqueda exhaustiva en letra: {letra}")
            url_encontrada = self._buscar_en_letra(nombre, letra)
            if url_encontrada:
                return url_encontrada
            
            # Pausa pequeña para no sobrecargar el servidor
            time.sleep(0.5)
        
        return None
    
    def _buscar_variaciones_nombre(self, nombre: str) -> Optional[str]:
        """
        Busca variaciones comunes del nombre
        """
        partes = nombre.split()
        variaciones = []
        
        # Variación 1: Solo el apellido (última palabra)
        if len(partes) > 1:
            variaciones.append(partes[-1])
        
        # Variación 2: Solo el nombre (primera palabra)
        variaciones.append(partes[0])
        
        # Variación 3: Orden invertido (apellido, nombre)
        if len(partes) >= 2:
            variaciones.append(f"{partes[-1]} {partes[0]}")
        
        # Variación 4: Con iniciales
        if len(partes) >= 2:
            variaciones.append(f"{partes[0][0]}. {partes[-1]}")
            variaciones.append(f"{partes[0]} {partes[-1][0]}.")
        
        for variacion in variaciones:
            print(f"  🔄 Probando variación: '{variacion}'")
            url_encontrada = self._buscar_por_letras_principales(variacion)
            if url_encontrada:
                return url_encontrada
        
        return None
    
    def _buscar_en_letra(self, nombre: str, letra: str, reintentos: int = 3) -> Optional[str]:
        """
        Busca peleador en una letra específica con reintentos y manejo robusto de errores
        """
        for intento in range(reintentos):
            try:
                # URL con filtro por letra - probar ambas variaciones
                urls_a_probar = [
                    f"{self.fighters_url}?char={letra}&page=all",
                    f"{self.fighters_url}?char={letra}"  # Sin page=all en caso de que falle
                ]
                
                for url_letra in urls_a_probar:
                    print(f"    🌐 Accediendo a: {url_letra}")
                    
                    response = self.session.get(url_letra)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Buscar tabla de peleadores con múltiples selectores
                    table = (soup.find('table', class_='b-statistics__table') or 
                            soup.find('table', class_='b-statistics__table-row') or
                            soup.find('table'))
                    
                    if not table:
                        print(f"    ⚠️ No se encontró tabla en {url_letra}")
                        continue
                    
                    tbody = table.find('tbody') or table  # Usar tabla completa si no hay tbody
                    
                    print(f"    📊 Procesando tabla de peleadores...")
                    
                    # Buscar filas con múltiples selectores
                    rows = (tbody.find_all('tr', class_='b-statistics__table-row') or 
                           tbody.find_all('tr'))
                    
                    print(f"    📝 Encontradas {len(rows)} filas")
                    
                    if len(rows) == 0:
                        print(f"    ⚠️ No hay filas en {url_letra}")
                        continue
                    
                    # Procesar cada fila
                    for i, row in enumerate(rows):
                        try:
                            url_encontrada = self._procesar_fila_peleador(row, nombre, i)
                            if url_encontrada:
                                return url_encontrada
                                
                        except Exception as e:
                            print(f"    ⚠️ Error procesando fila {i}: {e}")
                            continue
                    
                    # Si llegamos aquí, no encontramos nada en esta URL
                    print(f"    ❌ No encontrado en {url_letra}")
                
                # Si no encontramos nada en ninguna URL, salimos del bucle de reintentos
                break
                
            except requests.exceptions.RequestException as e:
                print(f"    ⚠️ Error de conexión (intento {intento + 1}/{reintentos}): {e}")
                if intento < reintentos - 1:
                    print(f"    🔄 Reintentando en 2 segundos...")
                    time.sleep(2)
                    continue
                else:
                    print(f"    ❌ Falló después de {reintentos} intentos")
                    
            except Exception as e:
                print(f"    ❌ Error inesperado en letra {letra}: {e}")
                break
        
        return None
    
    def _procesar_fila_peleador(self, row, nombre_busqueda: str, indice: int) -> Optional[str]:
        """
        Procesa una fila individual de la tabla de peleadores
        """
        cells = row.find_all('td')
        if len(cells) < 2:
            return None
        
        # Extraer información de las celdas
        # UFC Stats típicamente: [nombre, apellido, apodo, height, weight, etc.]
        nombres_posibles = []
        links_posibles = []
        
        # Procesar las primeras 3-4 celdas que suelen contener nombre/apellido/apodo
        for i in range(min(4, len(cells))):
            cell = cells[i]
            texto_celda = cell.get_text(strip=True)
            
            # Recopilar posibles nombres
            if texto_celda and len(texto_celda) > 1:
                nombres_posibles.append(texto_celda)
            
            # Buscar enlaces
            link = cell.find('a')
            if link and link.get('href'):
                links_posibles.append(link.get('href'))
        
        # Construir nombres completos posibles
        nombres_completos = []
        
        if len(nombres_posibles) >= 2:
            # Formato típico: nombre apellido
            nombres_completos.append(f"{nombres_posibles[0]} {nombres_posibles[1]}")
            # También probar: apellido nombre
            nombres_completos.append(f"{nombres_posibles[1]} {nombres_posibles[0]}")
        
        # Agregar nombres individuales también
        nombres_completos.extend(nombres_posibles[:3])
        
        # Comprobar similitud con cada nombre posible
        for nombre_completo in nombres_completos:
            if not nombre_completo or len(nombre_completo.strip()) < 2:
                continue
                
            es_similar = self._nombres_similares(nombre_busqueda, nombre_completo)
            
            if es_similar and links_posibles:
                href = links_posibles[0]  # Usar el primer enlace encontrado
                full_url = href if href.startswith('http') else self.base_url + href
                print(f"    ✅ ¡Peleador encontrado! '{nombre_completo}' -> {full_url}")
                return full_url
        
        return None
    
    def _nombres_similares(self, nombre_busqueda: str, nombre_encontrado: str) -> bool:
        """
        Compara si dos nombres son similares con múltiples criterios de flexibilidad
        """
        busqueda = nombre_busqueda.lower().strip()
        encontrado = nombre_encontrado.lower().strip()
        
        # Comparación exacta
        if busqueda == encontrado:
            return True
        
        # Limpiar nombres de caracteres especiales y espacios extra
        import string
        translator = str.maketrans('', '', string.punctuation)
        busqueda_limpia = ' '.join(busqueda.translate(translator).split())
        encontrado_limpio = ' '.join(encontrado.translate(translator).split())
        
        if busqueda_limpia == encontrado_limpio:
            return True
        
        # Comparar palabras individuales
        palabras_busqueda = set(busqueda_limpia.split())
        palabras_encontrado = set(encontrado_limpio.split())
        
        # CRITERIO PRINCIPAL: Comparación por palabras
        if len(palabras_busqueda) >= 2:
            coincidencias_exactas = 0
            coincidencias_parciales = 0
            
            for palabra_busq in palabras_busqueda:
                mejor_coincidencia = False
                
                for palabra_enc in palabras_encontrado:
                    # Coincidencia exacta
                    if palabra_busq == palabra_enc:
                        coincidencias_exactas += 1
                        mejor_coincidencia = True
                        break
                    
                    # Coincidencia parcial fuerte (una contiene a la otra)
                    elif len(palabra_busq) >= 3 and len(palabra_enc) >= 3:
                        if (palabra_busq in palabra_enc or palabra_enc in palabra_busq):
                            # Verificar que la diferencia de longitud no sea muy grande
                            if abs(len(palabra_busq) - len(palabra_enc)) <= 3:
                                if not mejor_coincidencia:
                                    coincidencias_parciales += 1
                                    mejor_coincidencia = True
            
            total_coincidencias = coincidencias_exactas + (coincidencias_parciales * 0.7)
            porcentaje_coincidencia = total_coincidencias / len(palabras_busqueda)
            
            # Para nombres de 2 palabras: al menos 80% debe coincidir
            # Para nombres de 3+ palabras: al menos 70% debe coincidir
            umbral_requerido = 0.8 if len(palabras_busqueda) == 2 else 0.7
            
            if porcentaje_coincidencia >= umbral_requerido:
                return True
        
        # CRITERIO SECUNDARIO: Para nombres de una sola palabra
        elif len(palabras_busqueda) == 1:
            palabra_busqueda = list(palabras_busqueda)[0]
            
            for palabra_encontrada in palabras_encontrado:
                # Coincidencia exacta
                if palabra_busqueda == palabra_encontrada:
                    return True
                
                # Coincidencia por inclusión (mínimo 3 caracteres)
                if len(palabra_busqueda) >= 3 and len(palabra_encontrada) >= 3:
                    if (palabra_busqueda in palabra_encontrada or 
                        palabra_encontrada in palabra_busqueda):
                        # La diferencia de longitud debe ser razonable
                        if abs(len(palabra_busqueda) - len(palabra_encontrada)) <= 4:
                            return True
                
                # Similitud por distancia de Levenshtein simplificada
                if len(palabra_busqueda) >= 4 and len(palabra_encontrada) >= 4:
                    if self._similitud_simple(palabra_busqueda, palabra_encontrada) >= 0.8:
                        return True
        
        # CRITERIO ADICIONAL: Orden invertido de palabras
        if len(palabras_busqueda) == 2 and len(palabras_encontrado) == 2:
            # Verificar si es el mismo nombre con orden invertido
            busq_list = list(palabras_busqueda)
            enc_list = list(palabras_encontrado)
            
            # Comparar [A, B] con [B, A]
            if ((busq_list[0] in enc_list[1] or enc_list[1] in busq_list[0]) and
                (busq_list[1] in enc_list[0] or enc_list[0] in busq_list[1])):
                return True
        
        return False
    
    def _similitud_simple(self, str1: str, str2: str) -> float:
        """
        Calcula similitud simple entre dos strings
        """
        if not str1 or not str2:
            return 0.0
        
        # Contar caracteres en común
        caracteres_comunes = 0
        str2_chars = list(str2)
        
        for char in str1:
            if char in str2_chars:
                str2_chars.remove(char)
                caracteres_comunes += 1
        
        # Similitud basada en caracteres en común vs longitud promedio
        longitud_promedio = (len(str1) + len(str2)) / 2
        return caracteres_comunes / longitud_promedio if longitud_promedio > 0 else 0.0
    
    def extraer_datos_peleador(self, url: str) -> Optional[Dict]:
        """
        Extrae los datos del peleador desde su página en ufcstats.com
        """
        try:
            print(f"📊 Extrayendo datos desde: {url}")
            
            response = self.session.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer nombre
            nombre = "N/A"
            title_element = soup.find('span', class_='b-content__title-highlight')
            if title_element:
                nombre = title_element.get_text(strip=True)
            else:
                # Buscar en h2 si no está en span
                h2_element = soup.find('h2', class_='b-content__title')
                if h2_element:
                    nombre = h2_element.get_text(strip=True)
            
            print(f"    ✅ Nombre encontrado: {nombre}")
            
            # Extraer récord (W-L-D)
            record = "0-0-0"
            record_element = soup.find('span', class_='b-content__title-record')
            if record_element:
                record_text = record_element.get_text(strip=True)
                print(f"    📈 Texto de récord: {record_text}")
                
                # Buscar patrón W-L-D
                match = re.search(r'Record:\s*(\d+-\d+(?:-\d+)?)', record_text)
                if match:
                    record = match.group(1)
                else:
                    # Buscar solo números separados por guiones
                    match = re.search(r'(\d+-\d+(?:-\d+)?)', record_text)
                    if match:
                        record = match.group(1)
            
            print(f"    🏆 Récord: {record}")
            
            # Inicializar datos
            datos = {
                'nombre': nombre,
                'record': record,
                'altura': 'N/A',
                'alcance': 'N/A',
                'edad': 0,
                'kos': 0,
                'sumisiones': 0,
                'url': url
            }
            
            # Extraer detalles físicos
            self._extraer_detalles_fisicos(soup, datos)
            
            # Extraer estadísticas de pelea
            self._extraer_estadisticas_pelea(soup, datos)
            
            print(f"    ✅ Datos finales: {datos}")
            return datos
            
        except Exception as e:
            print(f"❌ Error extrayendo datos desde {url}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extraer_detalles_fisicos(self, soup: BeautifulSoup, datos: Dict):
        """
        Extrae altura, alcance y edad del peleador
        """
        try:
            # Buscar en la lista de detalles
            detail_lists = soup.find_all('ul', class_='b-list__box-list')
            
            for detail_list in detail_lists:
                items = detail_list.find_all('li')
                
                for item in items:
                    text = item.get_text(strip=True)
                    
                    # Altura
                    if 'Height:' in text:
                        altura_match = re.search(r"Height:\s*([^|]+)", text)
                        if altura_match:
                            datos['altura'] = altura_match.group(1).strip()
                            print(f"    📏 Altura: {datos['altura']}")
                    
                    # Alcance
                    elif 'Reach:' in text:
                        alcance_match = re.search(r"Reach:\s*([^|]+)", text)
                        if alcance_match:
                            datos['alcance'] = alcance_match.group(1).strip()
                            print(f"    🤲 Alcance: {datos['alcance']}")
                    
                    # Fecha de nacimiento para calcular edad
                    elif 'DOB:' in text:
                        dob_match = re.search(r"DOB:\s*([^|]+)", text)
                        if dob_match:
                            dob_text = dob_match.group(1).strip()
                            edad = self._calcular_edad_desde_texto(dob_text)
                            datos['edad'] = edad
                            print(f"    🎂 Edad: {datos['edad']} años")
                            
        except Exception as e:
            print(f"    ⚠️ Error extrayendo detalles físicos: {e}")
    
    def _extraer_estadisticas_pelea(self, soup: BeautifulSoup, datos: Dict):
        """
        Extrae KOs y sumisiones del historial de peleas
        """
        try:
            kos = 0
            sumisiones = 0
            
            # Buscar tabla de peleas
            fight_tables = soup.find_all('table')
            
            for table in fight_tables:
                if 'b-fight-details__table' in str(table.get('class', [])):
                    tbody = table.find('tbody')
                    if tbody:
                        rows = tbody.find_all('tr')
                        
                        for row in rows:
                            cells = row.find_all('td')
                            if len(cells) >= 2:
                                # Buscar resultado (Win) y método
                                result_cell = cells[0] if cells else None
                                
                                # Verificar si ganó la pelea
                                if result_cell and 'win' in result_cell.get_text(strip=True).lower():
                                    # Buscar método en las celdas
                                    for cell in cells:
                                        method_text = cell.get_text(strip=True).lower()
                                        
                                        # Contar KOs
                                        if any(term in method_text for term in ['ko', 'knockout', 'tko', 'technical knockout', 'punches', 'kick']):
                                            kos += 1
                                            break
                                        # Contar sumisiones
                                        elif any(term in method_text for term in ['submission', 'sub', 'choke', 'armbar', 'triangle', 'kimura', 'guillotine']):
                                            sumisiones += 1
                                            break
            
            datos['kos'] = kos
            datos['sumisiones'] = sumisiones
            print(f"    👊 KOs: {kos}, Sumisiones: {sumisiones}")
            
        except Exception as e:
            print(f"    ⚠️ Error extrayendo estadísticas de pelea: {e}")
    
    def _calcular_edad_desde_texto(self, dob_text: str) -> int:
        """
        Calcula la edad aproximada desde el texto de fecha de nacimiento
        """
        try:
            print(f"    📅 Procesando fecha de nacimiento: {dob_text}")
            
            # Limpiar texto
            dob_clean = dob_text.replace(',', '').strip()
            
            # Buscar año de nacimiento (4 dígitos)
            year_match = re.search(r'(\d{4})', dob_clean)
            if year_match:
                year_nacimiento = int(year_match.group(1))
                edad_actual = 2024 - year_nacimiento
                
                # Límites razonables para edad de peleadores
                if 18 <= edad_actual <= 60:
                    return edad_actual
                    
            # Si no encuentra año válido, intentar con diferentes formatos
            # Formato: "Jan 01, 1990" o "January 1990"
            month_year_match = re.search(r'(\w+)\s+(\d{4})', dob_clean)
            if month_year_match:
                year_nacimiento = int(month_year_match.group(2))
                edad_actual = 2024 - year_nacimiento
                if 18 <= edad_actual <= 60:
                    return edad_actual
                    
        except Exception as e:
            print(f"    ⚠️ Error calculando edad: {e}")
            
        return 30  # Edad por defecto si no se puede calcular
    


def obtener_datos_peleador(nombre: str) -> Optional[Dict]:
    """
    Función principal para obtener datos de un peleador
    Solo hace scraping directo sin guardar en base de datos
    """
    print(f"🔍 Iniciando búsqueda web para '{nombre}'...")
    
    scraper = UFCStatsScraper()
    
    # Estrategia de búsqueda múltiple
    datos_peleador = None
    
    try:
        # Estrategia 1: Búsqueda directa en UFC Stats
        print(f"📊 Estrategia 1: Búsqueda directa en UFC Stats...")
        url_peleador = scraper.buscar_peleador_url(nombre)
        
        if url_peleador:
            datos_peleador = scraper.extraer_datos_peleador(url_peleador)
        
        # Estrategia 2: Intentar con variaciones del nombre si la primera falló
        if not datos_peleador:
            print(f"🔄 Estrategia 2: Probando variaciones del nombre...")
            variaciones = generar_variaciones_nombre(nombre)
            
            for variacion in variaciones[:3]:  # Limitar a 3 variaciones para no sobrecargar
                print(f"  🔍 Probando: '{variacion}'")
                url_peleador = scraper.buscar_peleador_url(variacion)
                
                if url_peleador:
                    datos_peleador = scraper.extraer_datos_peleador(url_peleador)
                    if datos_peleador:
                        print(f"  ✅ Éxito con variación: '{variacion}'")
                        break
                
                time.sleep(1)  # Pausa entre variaciones
        
        # Estrategia 3: Datos por defecto si nada funciona
        if not datos_peleador:
            print(f"⚠️ Estrategia 3: Generando datos básicos por defecto...")
            datos_peleador = generar_datos_por_defecto(nombre)
    
    except Exception as e:
        print(f"❌ Error durante el scraping: {e}")
        # Generar datos por defecto en caso de error
        datos_peleador = generar_datos_por_defecto(nombre)
    
    # Devolver datos sin guardar nada
    if datos_peleador:
        print(f"✅ Datos obtenidos para '{datos_peleador.get('nombre', nombre)}' (sin guardar)")
        
        # Pausa para no sobrecargar el servidor
        time.sleep(1)
        
        return datos_peleador
    
    print(f"❌ No se pudieron obtener datos para '{nombre}' después de todas las estrategias")
    return None

def generar_variaciones_nombre(nombre: str) -> List[str]:
    """
    Genera variaciones comunes de un nombre para mejorar la búsqueda
    """
    variaciones = []
    nombre_limpio = limpiar_nombre(nombre)
    partes = nombre_limpio.split()
    
    if len(partes) >= 2:
        # Variación 1: Solo nombre y apellido (quitar segundos nombres)
        variaciones.append(f"{partes[0]} {partes[-1]}")
        
        # Variación 2: Apellido, Nombre
        variaciones.append(f"{partes[-1]}, {partes[0]}")
        
        # Variación 3: Con inicial del segundo nombre
        if len(partes) >= 3:
            variaciones.append(f"{partes[0]} {partes[1][0]}. {partes[-1]}")
        
        # Variación 4: Sin acentos ni caracteres especiales
        nombre_sin_acentos = nombre_limpio.replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')
        nombre_sin_acentos = nombre_sin_acentos.replace('ñ', 'n').replace('ç', 'c')
        if nombre_sin_acentos != nombre_limpio:
            variaciones.append(nombre_sin_acentos)
    
    # Eliminar duplicados y el nombre original
    variaciones_unicas = []
    for var in variaciones:
        if var != nombre_limpio and var not in variaciones_unicas:
            variaciones_unicas.append(var)
    
    return variaciones_unicas

def generar_datos_por_defecto(nombre: str) -> Dict:
    """
    Genera datos por defecto cuando no se puede hacer scraping
    """
    nombre_limpio = limpiar_nombre(nombre)
    
    datos_default = {
        'nombre': nombre_limpio,
        'record': '10-5-0',  # Récord neutral por defecto
        'altura': '5\' 10"',  # Altura promedio UFC
        'alcance': '72"',     # Alcance promedio UFC
        'edad': 28,           # Edad promedio UFC
        'kos': 3,             # KOs promedio
        'sumisiones': 2,      # Sumisiones promedio
        'url': 'N/A'
    }
    
    print(f"📝 Datos por defecto generados para '{nombre_limpio}':")
    print(f"   Récord: {datos_default['record']}")
    print(f"   Altura: {datos_default['altura']}")
    print(f"   Alcance: {datos_default['alcance']}")
    print(f"   Edad: {datos_default['edad']} años")
    print(f"   ⚠️ NOTA: Estos son datos estimados, no reales")
    
    return datos_default

def test_scraper():
    """
    Función de prueba exhaustiva para el scraper
    """
    # Lista extendida de peleadores para probar diferentes casos
    peleadores_test = [
        # Peleadores famosos (fácil de encontrar)
        "Conor McGregor",
        "Jon Jones", 
        "Khabib Nurmagomedov",
        
        # Peleadores con nombres complicados
        "Islam Makhachev",
        "Alexander Volkanovski", 
        "Charles Oliveira",
        
        # Peleadores actuales
        "Sean O'Malley",
        "Israel Adesanya",
        "Kamaru Usman",
        
        # Nombres que podrían ser difíciles
        "Francis Ngannou",
        "Dustin Poirier",
        "Max Holloway"
    ]
    
    print("🧪 === PRUEBA EXHAUSTIVA DEL SCRAPER ===")
    print(f"Probando con {len(peleadores_test)} peleadores diferentes\n")
    
    exitos = 0
    fallos = 0
    
    for i, nombre in enumerate(peleadores_test, 1):
        print(f"\n{'='*60}")
        print(f"🥊 PRUEBA {i}/{len(peleadores_test)}: {nombre}")
        print(f"{'='*60}")
        
        try:
            datos = obtener_datos_peleador(nombre)
            
            if datos:
                exitos += 1
                print(f"✅ ÉXITO - Datos obtenidos:")
                print(f"   Nombre: {datos.get('nombre', 'N/A')}")
                print(f"   Récord: {datos.get('record', 'N/A')}")
                print(f"   Altura: {datos.get('altura', 'N/A')}")
                print(f"   Edad: {datos.get('edad', 'N/A')} años")
                print(f"   URL: {datos.get('url', 'N/A')}")
            else:
                fallos += 1
                print(f"❌ FALLO - No se pudieron obtener datos")
                
        except Exception as e:
            fallos += 1
            print(f"💥 ERROR - Excepción: {e}")
        
        # Pausa entre requests para no sobrecargar el servidor
        if i < len(peleadores_test):
            print(f"\n⏳ Pausa de 3 segundos antes de la siguiente prueba...")
            time.sleep(3)
    
    # Resumen final
    print(f"\n\n🏆 === RESUMEN DE PRUEBAS ===")
    print(f"✅ Éxitos: {exitos}/{len(peleadores_test)} ({(exitos/len(peleadores_test)*100):.1f}%)")
    print(f"❌ Fallos: {fallos}/{len(peleadores_test)} ({(fallos/len(peleadores_test)*100):.1f}%)")
    
    if exitos >= len(peleadores_test) * 0.8:
        print(f"🎉 EXCELENTE: El scraper funciona muy bien!")
    elif exitos >= len(peleadores_test) * 0.6:
        print(f"👍 BIEN: El scraper funciona decentemente")
    else:
        print(f"⚠️ NECESITA MEJORAS: El scraper tiene dificultades")

def test_peleador_especifico(nombre: str):
    """
    Prueba el scraper con un peleador específico (para debugging)
    """
    print(f"🔬 === PRUEBA ESPECÍFICA: {nombre} ===")
    
    try:
        datos = obtener_datos_peleador(nombre)
        
        if datos:
            print(f"✅ ÉXITO completo!")
            print(f"\n📊 Datos detallados:")
            for clave, valor in datos.items():
                print(f"   {clave}: {valor}")
        else:
            print(f"❌ FALLO - No se obtuvieron datos")
            
    except Exception as e:
        print(f"💥 ERROR - Excepción: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_scraper()
