# Buscador de Gasolineras

Aplicación web para descargar y consultar información de gasolineras en España utilizando los datos del Ministerio de Industria, Comercio y Turismo.

## Características

- **Descarga de datos**: Descarga los datos actualizados de todas las gasolineras con barra de progreso
- **Búsqueda geolocalizada**: Encuentra gasolineras cercanas a tu ubicación
- **Filtros avanzados**: Filtra por tipo de combustible, empresa y distancia máxima
- **Comparación de precios**: Visualiza y compara los precios de diferentes combustibles
- **Agrupación inteligente de empresas**: Las empresas similares se agrupan automáticamente para facilitar la búsqueda

## Requisitos

- Python 3.8 o superior
- Navegador web moderno (Chrome, Firefox, Safari, Edge)

## Instalación

1. **Clonar o descargar los archivos del proyecto**

2. **Instalar las dependencias de Python**:
```bash
pip install -r requirements.txt
```

## Estructura del proyecto

```
proyecto/
│
├── app.py              # Backend Flask principal
├── utils.py            # Funciones y constantes compartidas
├── download_service.py # Servicio de descarga de datos
├── search_service.py   # Servicio de búsqueda de gasolineras
├── index.html          # Frontend Vue.js
├── requirements.txt    # Dependencias Python
├── README.md          # Este archivo
└── downloads/         # Carpeta donde se guardan los archivos descargados (se crea automáticamente)
```

## Uso

1. **Iniciar el servidor Flask**:
```bash
python app.py
```

2. **Acceder a la aplicación**:

Abre tu navegador y ve a: `http://127.0.0.1:5000/` o `http://localhost:5000/`

**Importante**: El archivo `index.html` debe estar en el mismo directorio que `app.py` para que Flask pueda servirlo correctamente.

3. **Descargar datos**:
   - Ve a la pestaña "Descargar Datos"
   - Haz clic en "Iniciar Descarga"
   - Espera a que se complete la descarga (verás una barra de progreso)
   - El archivo se guardará con un nombre que incluye la fecha y hora

4. **Buscar gasolineras**:
   - Ve a la pestaña "Buscar Gasolineras"
   - Selecciona un archivo de datos descargado
   - Configura tu ubicación:
     - Usa "Usar mi ubicación" para geolocalización GPS
     - Usa "Ubicación por IP" para una ubicación aproximada
     - O introduce las coordenadas manualmente
   - Configura los filtros opcionales:
     - Distancia máxima (en kilómetros)
     - Tipo de combustible
     - Empresa/marca específica
   - Haz clic en "Buscar Gasolineras"
   - Los resultados se mostrarán ordenados por distancia
   - Puedes ver las gasolineras en el mapa interactivo

## Características técnicas

### Backend (Flask)
- **Arquitectura modular**: Código organizado en servicios separados
  - `app.py`: Rutas y configuración principal
  - `utils.py`: Funciones auxiliares y constantes
  - `download_service.py`: Lógica de descarga de datos
  - `search_service.py`: Lógica de búsqueda y filtrado
- API RESTful con endpoints para:
  - Descarga de datos con seguimiento de progreso
  - Listado de archivos descargados
  - Búsqueda de gasolineras con filtros
  - Obtención de empresas únicas con agrupación inteligente
  - Geolocalización por IP
- Cálculo de distancias usando la fórmula de Haversine
- Manejo de descargas asíncronas con threading
- Normalización y agrupación automática de nombres de empresas

### Frontend (Vue.js)
- Interfaz reactiva y moderna
- Componentes interactivos con animaciones
- Integración con Leaflet para mapas
- Diseño responsive
- Gestión de estado local
- Actualización en tiempo real del progreso de descarga

## Notas de seguridad

- La aplicación usa CORS habilitado para desarrollo local
- Para producción, configura CORS apropiadamente
- Los archivos se guardan localmente en el servidor

## Solución de problemas

1. **Error de conexión al descargar datos**:
   - El servidor del Ministerio puede tener restricciones o estar temporalmente no disponible
   - Intenta usar el botón "Intentar Método Alternativo" si aparece
   - Verifica que tienes conexión a internet
   - Algunos antivirus o firewalls pueden bloquear la conexión
   - Intenta en diferentes momentos del día (el servidor puede estar sobrecargado)
   - Si el problema persiste, puedes descargar manualmente el archivo desde:
     `https://sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/`
     y guardarlo en la carpeta `downloads/` con el formato `gasolineras_YYYYMMDD_HHMMSS.json`

2. **Error de CORS**: Asegúrate de acceder a la aplicación a través de `http://localhost:5000` (no abriendo el archivo HTML directamente)

3. **Error de conexión al servidor Flask**: Verifica que el servidor Flask esté ejecutándose en el puerto 5000

4. **Geolocalización no funciona**: 
   - Verifica que tu navegador tenga permisos de ubicación
   - Usa HTTPS para geolocalización en producción
   - Como alternativa, usa "Ubicación por IP" o introduce las coordenadas manualmente

5. **Descarga lenta**: La descarga puede tardar dependiendo de tu conexión, el archivo es de varios MB

## Mejoras futuras

- Visualización en mapa de las gasolineras encontradas
- Cache de datos para mejorar rendimiento
- Exportación de resultados a CSV/Excel
- Histórico de precios
- Notificaciones de cambios de precio
- Rutas optimizadas entre gasolineras