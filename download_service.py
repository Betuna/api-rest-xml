import requests
import json
import os
import time
import threading
from datetime import datetime
from flask import jsonify
from utils import DOWNLOAD_DIR, MINISTERIO_URL, DEFAULT_HEADERS

class DownloadService:
    def __init__(self):
        self.download_status = {
            'progress': 0,
            'status': 'idle',
            'filename': None,
            'error': None
        }
    
    def get_status(self):
        """Devuelve el estado actual de la descarga"""
        return self.download_status
    
    def start_download(self):
        """Inicia la descarga de datos en un hilo separado"""
        if self.download_status['status'] == 'downloading':
            return jsonify({'error': 'Ya hay una descarga en progreso'}), 400
        
        # Resetear estado
        self.download_status = {
            'progress': 0,
            'status': 'idle',
            'filename': None,
            'error': None
        }
        
        # Iniciar descarga en hilo separado
        thread = threading.Thread(target=self._download_data)
        thread.start()
        
        return jsonify({'message': 'Descarga iniciada'})
    
    def start_alternative_download(self):
        """Inicia la descarga alternativa"""
        if self.download_status['status'] == 'downloading':
            return jsonify({'error': 'Ya hay una descarga en progreso'}), 400
        
        # Resetear estado
        self.download_status = {
            'progress': 0,
            'status': 'idle',
            'filename': None,
            'error': None
        }
        
        # Iniciar descarga alternativa
        thread = threading.Thread(target=self._download_alternative)
        thread.start()
        
        return jsonify({'message': 'Descarga alternativa iniciada'})
    
    def _download_data(self):
        """Realiza la descarga de los datos"""
        try:
            self.download_status['status'] = 'downloading'
            self.download_status['progress'] = 10
            
            # Realizar la petición con reintentos
            session = requests.Session()
            retries = 3
            response = None
            
            for attempt in range(retries):
                try:
                    response = session.get(
                        MINISTERIO_URL,
                        headers=DEFAULT_HEADERS,
                        timeout=30,
                        verify=True
                    )
                    response.raise_for_status()
                    break
                except requests.exceptions.RequestException as e:
                    if attempt == retries - 1:
                        raise e
                    time.sleep(2)
            
            self.download_status['progress'] = 30
            
            # Descargar el contenido
            content = response.content
            
            self.download_status['progress'] = 70
            
            # Guardar el archivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'gasolineras_{timestamp}.json'
            filepath = os.path.join(DOWNLOAD_DIR, filename)
            
            with open(filepath, 'wb') as f:
                f.write(content)
            
            self.download_status['progress'] = 90
            
            # Verificar que es JSON válido
            with open(filepath, 'r', encoding='utf-8') as f:
                json.load(f)
            
            self.download_status['progress'] = 100
            self.download_status['status'] = 'completed'
            self.download_status['filename'] = filename
            self.download_status['error'] = None
            
        except requests.exceptions.ConnectionError:
            self._set_error('Error de conexión: El servidor no responde. Intenta más tarde.')
        except requests.exceptions.Timeout:
            self._set_error('Tiempo de espera agotado. El servidor tarda demasiado.')
        except requests.exceptions.HTTPError as e:
            self._set_error(f'Error HTTP: {e.response.status_code}')
        except json.JSONDecodeError:
            self._set_error('El archivo descargado no es un JSON válido')
        except Exception as e:
            self._set_error(f'Error inesperado: {str(e)}')
        finally:
            session.close()
    
    def _download_alternative(self):
        """Método alternativo de descarga usando urllib"""
        try:
            import urllib.request
            import ssl
            
            self.download_status['status'] = 'downloading'
            self.download_status['progress'] = 10
            
            # Crear contexto SSL
            context = ssl.create_default_context()
            
            # Configurar request
            req = urllib.request.Request(MINISTERIO_URL)
            req.add_header('User-Agent', DEFAULT_HEADERS['User-Agent'])
            
            self.download_status['progress'] = 30
            
            # Descargar
            with urllib.request.urlopen(req, context=context, timeout=60) as response:
                content = response.read()
            
            self.download_status['progress'] = 70
            
            # Guardar archivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'gasolineras_{timestamp}.json'
            filepath = os.path.join(DOWNLOAD_DIR, filename)
            
            with open(filepath, 'wb') as f:
                f.write(content)
            
            self.download_status['progress'] = 90
            
            # Verificar JSON
            with open(filepath, 'r', encoding='utf-8') as f:
                json.load(f)
            
            self.download_status['progress'] = 100
            self.download_status['status'] = 'completed'
            self.download_status['filename'] = filename
            self.download_status['error'] = None
            
        except Exception as e:
            self._set_error(f'Error en descarga alternativa: {str(e)}')
    
    def _set_error(self, error_message):
        """Establece un error en el estado de descarga"""
        self.download_status['status'] = 'error'
        self.download_status['error'] = error_message
        self.download_status['progress'] = 0
    
    def test_connection(self):
        """Prueba la conexión con el servidor"""
        try:
            response = requests.head(
                MINISTERIO_URL,
                headers={'User-Agent': DEFAULT_HEADERS['User-Agent']},
                timeout=10
            )
            return jsonify({
                'status': 'success',
                'code': response.status_code,
                'message': 'Conexión exitosa con el servidor'
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    def list_files(self):
        """Lista los archivos descargados"""
        files = []
        for filename in os.listdir(DOWNLOAD_DIR):
            if filename.endswith('.json'):
                filepath = os.path.join(DOWNLOAD_DIR, filename)
                stats = os.stat(filepath)
                files.append({
                    'filename': filename,
                    'size': stats.st_size,
                    'created': datetime.fromtimestamp(stats.st_mtime).isoformat()
                })
        
        return sorted(files, key=lambda x: x['created'], reverse=True)