from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from download_service import DownloadService
from search_service import SearchService
from utils import DOWNLOAD_DIR

app = Flask(__name__)
CORS(app)

# Crear directorio de descargas si no existe
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# Instancias de servicios
download_service = DownloadService()
search_service = SearchService()

@app.route('/')
def index():
    """Sirve la página principal"""
    if os.path.exists('index.html'):
        with open('index.html', 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Buscador de Gasolineras</title>
        </head>
        <body>
            <h1>Error: No se encontró index.html</h1>
            <p>Por favor, asegúrate de que el archivo index.html esté en el mismo directorio que app.py</p>
        </body>
        </html>
        '''

@app.route('/api/download', methods=['POST'])
def start_download():
    """Inicia la descarga de datos"""
    return download_service.start_download()

@app.route('/api/download/status', methods=['GET'])
def get_download_status():
    """Obtiene el estado actual de la descarga"""
    return jsonify(download_service.get_status())

@app.route('/api/download/alternative', methods=['POST'])
def download_alternative():
    """Método alternativo de descarga"""
    return download_service.start_alternative_download()

@app.route('/api/files', methods=['GET'])
def list_files():
    """Lista los archivos descargados disponibles"""
    return jsonify(download_service.list_files())

@app.route('/api/stations/search', methods=['POST'])
def search_stations():
    """Busca gasolineras cercanas a las coordenadas proporcionadas"""
    return search_service.search_stations(request.json)

@app.route('/api/companies/<filename>', methods=['GET'])
def get_companies(filename):
    """Obtiene la lista de empresas únicas del archivo"""
    return search_service.get_companies(filename)

@app.route('/api/location/ip', methods=['GET'])
def get_location_by_ip():
    """Obtiene la ubicación aproximada por IP"""
    return search_service.get_location_by_ip()

@app.route('/api/test-connection', methods=['GET'])
def test_connection():
    """Prueba la conexión con el servidor del Ministerio"""
    return download_service.test_connection()

if __name__ == '__main__':
    app.run(debug=True, port=5000)