"""
Cliente de Gemini de la app Analista de datos CSV.

Responsabilidades principales:
- Leer la clave de API desde la variable de entorno GEMINI_API_KEY (sin exponerla en el código).
- Configurar el modelo gratuito gemini-3.5-flash-lite (sobrescribible vía GEMINI_MODELO).
- Controlar el consumo mediante un contador diario sincronizado para proteger la cuota gratuita.
- Gestionar reintentos automáticos ante errores temporales del servidor (500 / 503) y límites de tasa (429).
"""
import os
import datetime
import threading
import time

from google import genai
from google.genai import errors, types

# Configuración del modelo y límite máximo de peticiones permitidas por día
MODELO = os.environ.get("GEMINI_MODELO", "gemini-3.5-flash-lite")
LIMITE_DIARIO = int(os.environ.get("LIMITE_DIARIO", "50"))   # consultas por día para toda la app

# Variables de estado global para reutilizar la conexión y controlar la concurrencia
_cliente = None                        # instancia única del cliente (patrón Singleton)
_bloqueo = threading.Lock()            # candado para evitar condiciones de carrera entre usuarios simultáneos
_contador = {"fecha": None, "usadas": 0}  # registro en memoria del consumo diario


def _obtener_cliente():
    """Inicializa y devuelve el cliente de Gemini una sola vez usando la clave del entorno."""
    global _cliente
    if _cliente is None:
        # Recuperamos la API key inyectada en el entorno (Colab o Render)
        clave = os.environ.get("GEMINI_API_KEY")
        if not clave:
            raise RuntimeError("Falta la variable de entorno GEMINI_API_KEY.")
        _cliente = genai.Client(api_key=clave)
    return _cliente


def _reiniciar_si_cambio_el_dia():
    """Compara la fecha actual con la registrada y reinicia el contador a cero si es un nuevo día."""
    hoy = datetime.date.today()
    if _contador["fecha"] != hoy:
        _contador["fecha"] = hoy
        _contador["usadas"] = 0


def consultas_restantes():
    """Calcula de forma segura cuántas consultas quedan disponibles en la cuota del día."""
    with _bloqueo:
        _reiniciar_si_cambio_el_dia()
        return max(LIMITE_DIARIO - _contador["usadas"], 0)


def preguntar(contenido, esquema=None, instrucciones=None):
    """
    Envía una consulta a Gemini y devuelve la respuesta completa.

    Parámetros:
    - contenido:     texto del prompt o historial de conversación estructurado.
    - esquema:       clase Pydantic opcional; obliga a Gemini a responder un JSON válido con esos campos.
    - instrucciones: rol y reglas del sistema (system_instruction), separadas del mensaje del usuario.
    """
    # 1. Validación y descuento preventivo de la cuota diaria antes de llamar a la API
    with _bloqueo:
        _reiniciar_si_cambio_el_dia()
        if _contador["usadas"] >= LIMITE_DIARIO:
            raise RuntimeError("Se agotó la cuota diaria de la app. Intenta de nuevo mañana.")
        _contador["usadas"] += 1

    # 2. Construcción de parámetros opcionales (instrucciones de sistema y salida estructurada JSON)
    opciones = {}
    if instrucciones:
        opciones["system_instruction"] = instrucciones
    if esquema is not None:
        opciones["response_mime_type"] = "application/json"
        opciones["response_schema"] = esquema
    configuracion = types.GenerateContentConfig(**opciones) if opciones else None

    # 3. Ejecución de la consulta con política de reintento (máximo 2 intentos ante saturación)
    for intento in (1, 2):
        try:
            return _obtener_cliente().models.generate_content(
                model=MODELO, contents=contenido, config=configuracion
            )
        except errors.ServerError:
            # Si el servidor de Google devuelve error 500 o 503, esperamos 4 segundos y reintentamos una vez
            if intento == 2:            # segundo fallo seguido: se notifica al usuario
                raise RuntimeError("Gemini está saturado en este momento. Intenta de nuevo en un minuto.")
            time.sleep(4)
        except errors.ClientError as e:
            # Si superamos el límite de peticiones por minuto (HTTP 429), informamos con claridad
            if e.code == 429:
                raise RuntimeError("Se alcanzó el límite de consultas por minuto de Gemini. "
                                   "Espera un minuto e intenta de nuevo.")
            raise
