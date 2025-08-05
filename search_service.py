import os
import json
import requests
from flask import jsonify
from utils import (
    DOWNLOAD_DIR, 
    haversine, 
    normalize_company_name, 
    group_similar_companies,
    format_fuel_prices
)

class SearchService:
    def search_stations(self, data):
        """Busca gasolineras cercanas a las coordenadas proporcionadas"""
        # Validar parámetros
        lat = data.get('latitude')
        lon = data.get('longitude')
        filename = data.get('filename')
        max_distance = data.get('maxDistance', 10)
        fuel_type = data.get('fuelType', None)
        company = data.get('company', None)
        
        if not all([lat, lon, filename]):
            return jsonify({'error': 'Faltan parámetros requeridos'}), 400
        
        filepath = os.path.join(DOWNLOAD_DIR, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        try:
            # Cargar datos del archivo
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            stations = data.get('ListaEESSPrecio', [])
            results = []
            
            for station in stations:
                # Obtener coordenadas
                try:
                    station_lat = float(station.get('Latitud', '').replace(',', '.'))
                    station_lon = float(station.get('Longitud (WGS84)', '').replace(',', '.'))
                except:
                    continue
                
                # Calcular distancia
                distance = haversine(lon, lat, station_lon, station_lat)
                
                # Filtrar por distancia
                if distance > max_distance:
                    continue
                
                # Filtrar por empresa
                if company:
                    if not self._matches_company(station.get('Rótulo', ''), company):
                        continue
                
                # Crear objeto de resultado
                result = {
                    'id': station.get('IDEESS'),
                    'name': station.get('Rótulo'),
                    'address': station.get('Dirección'),
                    'locality': station.get('Localidad'),
                    'province': station.get('Provincia'),
                    'latitude': station_lat,
                    'longitude': station_lon,
                    'distance': round(distance, 2),
                    'schedule': station.get('Horario'),
                    'prices': format_fuel_prices(station)
                }
                
                # Filtrar por tipo de combustible
                if fuel_type and fuel_type not in result['prices']:
                    continue
                
                results.append(result)
            
            # Ordenar por distancia
            results.sort(key=lambda x: x['distance'])
            
            return jsonify({
                'total': len(results),
                'results': results[:50]  # Limitar a 50 resultados
            })
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    def get_companies(self, filename):
        """Obtiene la lista de empresas únicas del archivo"""
        filepath = os.path.join(DOWNLOAD_DIR, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extraer todas las empresas
            companies = set()
            for station in data.get('ListaEESSPrecio', []):
                company = station.get('Rótulo')
                if company:
                    companies.add(company)
            
            # Agrupar empresas similares
            unique_companies = group_similar_companies(companies)
            
            return jsonify(unique_companies)
            
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    def get_location_by_ip(self):
        """Obtiene la ubicación aproximada por IP"""
        try:
            # Usar ip-api.com (servicio gratuito)
            response = requests.get(
                'http://ip-api.com/json/?fields=status,lat,lon,city,country',
                timeout=5
            )
            data = response.json()
            
            if data['status'] == 'success':
                return jsonify({
                    'latitude': data['lat'],
                    'longitude': data['lon'],
                    'city': data.get('city', 'Desconocida'),
                    'country': data.get('country', 'Desconocido')
                })
            else:
                return jsonify({'error': 'No se pudo obtener la ubicación'}), 404
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    def _matches_company(self, station_company, search_company):
        """Verifica si el nombre de la empresa coincide con la búsqueda"""
        if not station_company or not search_company:
            return False
        
        # Normalizar ambos nombres
        normalized_station = normalize_company_name(station_company)
        normalized_search = search_company.strip().upper()
        
        # Buscar coincidencia
        return normalized_search in normalized_station or normalized_search in station_company.upper()