import re
from math import radians, cos, sin, asin, sqrt

# Constantes
DOWNLOAD_DIR = 'downloads'
MINISTERIO_URL = 'https://sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/'

# Headers para las peticiones HTTP
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Cache-Control': 'no-cache'
}

def haversine(lon1, lat1, lon2, lat2):
    """
    Calcula la distancia en kilómetros entre dos puntos
    usando la fórmula de Haversine
    """
    # Convertir grados a radianes
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    
    # Fórmula de Haversine
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371  # Radio de la Tierra en kilómetros
    return c * r

def normalize_company_name(company_name):
    """
    Normaliza el nombre de una empresa eliminando variaciones comunes
    """
    if not company_name:
        return ""
    
    # Convertir a mayúsculas y normalizar espacios
    normalized = ' '.join(company_name.strip().upper().split())
    
    # Eliminar números al final (ej: "REPSOL 1234" -> "REPSOL")
    normalized = re.sub(r'\s+\d+$', '', normalized)
    
    # Eliminar códigos entre paréntesis
    normalized = re.sub(r'\s*\([^)]*\)', '', normalized)
    
    # Eliminar sufijos legales
    normalized = re.sub(r'\s+(S\.L\.|S\.A\.|S\.L|S\.A|SL|SA)\.?$', '', normalized)
    
    # Eliminar prefijos comunes
    normalized = re.sub(r'^E\.S\.\s+', '', normalized)
    normalized = re.sub(r'^ES\s+', '', normalized)
    
    # Normalizar espacios de nuevo
    normalized = ' '.join(normalized.strip().split())
    
    return normalized

def group_similar_companies(companies):
    """
    Agrupa empresas similares y devuelve una lista de nombres únicos
    """
    company_groups = {}
    
    for company in companies:
        base_name = normalize_company_name(company)
        
        if base_name:
            if base_name not in company_groups:
                company_groups[base_name] = []
            company_groups[base_name].append(company)
    
    # Crear lista final de empresas únicas
    unique_companies = []
    for base_name, variations in company_groups.items():
        # Usar la variación más corta como representante
        representative = min(variations, key=len)
        # Convertir de vuelta a formato título para mejor presentación
        unique_companies.append(representative.title())
    
    return sorted(unique_companies)

def format_fuel_prices(station):
    """
    Extrae y formatea los precios de combustible de una estación
    """
    fuel_fields = {
        'gasolina95': 'Precio Gasolina 95 E5',
        'gasolina98': 'Precio Gasolina 98 E5',
        'gasoleo': 'Precio Gasoleo A',
        'gasoleoPlus': 'Precio Gasoleo Premium',
        'glp': 'Precio Gases licuados del petróleo'
    }
    
    prices = {}
    for key, field in fuel_fields.items():
        price = station.get(field, '')
        if price:
            try:
                prices[key] = float(price.replace(',', '.'))
            except:
                pass
    
    return prices