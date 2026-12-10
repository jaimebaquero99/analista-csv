"""
Analista de datos CSV: app web para perfilar, graficar e interpretar un archivo CSV,
con Gemini como asistente y pandas como fuente de las cifras.

Pestañas: Introducción, Inicio, Cargar, Analizar, Explorar y Preguntar.
Los servicios están en analista.py; las reglas fijas, en reglas.py; los gráficos, en dibujo.py;
los datos de ejemplo, en datos_ejemplo.py.
"""
import os
import gradio as gr

import analista
import gemini_cliente as gc

# ---------- Personalización Visual: Portada Académica (Pestaña Introducción) ----------

INTRODUCCION_HTML = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&family=JetBrains+Mono:wght@500&display=swap');

  .usta-portal {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: #0f172a !important;
    max-width: 1120px;
    margin: 0 auto;
    padding: 4px 0 16px 0;
  }
  .usta-portal h1, .usta-portal h2, .usta-portal h3 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    letter-spacing: -0.02em;
  }
  .usta-hero {
    background: linear-gradient(135deg, #090d16 0%, #111c3a 55%, #1e3a8a 100%) !important;
    padding: 36px 40px;
    border-radius: 16px;
    margin-bottom: 22px;
    box-shadow: 0 10px 28px rgba(15, 23, 42, 0.22);
    border: 1px solid rgba(255, 255, 255, 0.1);
  }
  .usta-hero-title {
    color: #ffffff !important;
    font-size: 32px !important;
    font-weight: 800 !important;
    margin: 10px 0 12px 0 !important;
    line-height: 1.2 !important;
  }
  .usta-hero-sub {
    color: #cbd5e1 !important;
    font-size: 15.5px !important;
    line-height: 1.6 !important;
    margin: 0 !important;
    max-width: 840px;
  }
  .usta-hero-sub b {
    color: #ffffff !important;
  }
  .usta-card {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px;
    padding: 24px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
  }
  .usta-card-title {
    color: #0f172a !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    margin: 0 0 12px 0 !important;
    padding-bottom: 10px;
    border-bottom: 1px solid #f1f5f9;
  }
  .usta-text {
    color: #334155 !important;
    font-size: 14.5px !important;
    line-height: 1.65 !important;
    margin: 0 0 10px 0 !important;
  }
  .usta-text b {
    color: #0f172a !important;
  }
  .usta-code {
    font-family: 'JetBrains Mono', monospace !important;
    background: #eff6ff !important;
    color: #1d4ed8 !important;
    padding: 2px 6px;
    border-radius: 5px;
    font-size: 12.5px !important;
  }
</style>

<div class="usta-portal">

  <!-- Banner Institucional con alto contraste -->
  <div class="usta-hero">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 8px;">
      <span style="background: rgba(255,255,255,0.12); color: #f8fafc !important; border: 1px solid rgba(255,255,255,0.2); padding: 5px 14px; border-radius: 999px; font-size: 12px; font-weight: 600; letter-spacing: 0.4px;">
        UNIVERSIDAD SANTO TOMÁS · FACULTAD DE ESTADÍSTICA
      </span>
      <span style="background: #fbbf24; color: #090d16 !important; padding: 5px 14px; border-radius: 999px; font-size: 12px; font-weight: 700;">
        MAESTRÍA EN CIENCIA DE DATOS · COMPUTACIÓN EN LA NUBE
      </span>
    </div>
    <h1 class="usta-hero-title">
      Copiloto Analítico de Datos CSV en la Nube
    </h1>
    <p class="usta-hero-sub">
      Plataforma web de analítica exploratoria híbrida que combina cómputo determinista en <b>Python (pandas + Matplotlib)</b> con asistencia estructurada de <b>Google Gemini</b>, auditoría matemática de cifras y privacidad desde el diseño.
    </p>
  </div>

  <!-- Contexto y Créditos del Equipo -->
  <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 18px; margin-bottom: 20px;">
    <div class="usta-card">
      <h3 class="usta-card-title">📌 Propósito y Enfoque Metodológico</h3>
      <p class="usta-text">
        Incorporar modelos de lenguaje (LLMs) directamente sobre tablas de datos suele introducir dos riesgos críticos: la <b>exposición de información personal o confidencial</b> y la <b>alucinación de cálculos estadísticos</b>.
      </p>
      <p class="usta-text" style="margin-bottom: 0 !important;">
        Esta solución separa estrictamente las responsabilidades: <b>pandas</b> y <b>Matplotlib</b> ejecutan el perfilamiento, las auditorías de calidad, las métricas exactas y las visualizaciones; <b>Gemini</b> opera únicamente sobre estadísticas agregadas en formato JSON estructurado para proponer gráficos e interpretar hallazgos verificados automáticamente.
      </p>
    </div>

    <div class="usta-card" style="background: #f8fafc !important;">
      <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; color: #475569 !important; font-weight: 700; margin-bottom: 10px;">
        Equipo de Desarrollo
      </div>
      <ul style="margin: 0 0 18px 0; padding-left: 18px; font-size: 14px; color: #0f172a !important; line-height: 1.8;">
        <li><b style="color: #0f172a !important;">Jaime Andrés Baquero García</b></li>
        <li><b style="color: #0f172a !important;">Juan Sebastián López Rivera</b></li>
        <li><b style="color: #0f172a !important;">Vasty Yineth Olivar Jácome</b></li>
      </ul>
      <div style="border-top: 1px solid #cbd5e1; padding-top: 14px;">
        <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; color: #b45309 !important; font-weight: 700; margin-bottom: 3px;">
          Docente Director
        </div>
        <div style="font-size: 15px; font-weight: 700; color: #0f172a !important;">
          Iván Darío Ladino Vega
        </div>
        <div style="font-size: 12.5px; color: #475569 !important;">
          Asignatura: Computación en la Nube
        </div>
      </div>
    </div>
  </div>

  <!-- Arquitectura en 3 Capas -->
  <div class="usta-card">
    <h3 class="usta-card-title">🏗️ Arquitectura Híbrida de la Solución</h3>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px;">
      <div style="background: #f8fafc !important; border: 1px solid #e2e8f0; border-top: 4px solid #2563eb; padding: 16px; border-radius: 10px;">
        <div style="font-weight: 700; font-size: 14.5px; color: #1e3a8a !important; margin-bottom: 6px;">1. Motor Determinista (Python)</div>
        <div style="font-size: 13.5px; color: #334155 !important; line-height: 1.55;">
          <span class="usta-code">reglas.py</span> y <span class="usta-code">dibujo.py</span> detectan esquemas, ejecutan 6 pruebas de calidad, enmascaran datos personales y generan gráficos con código reproducible.
        </div>
      </div>
      <div style="background: #f8fafc !important; border: 1px solid #e2e8f0; border-top: 4px solid #059669; padding: 16px; border-radius: 10px;">
        <div style="font-weight: 700; font-size: 14.5px; color: #065f46 !important; margin-bottom: 6px;">2. Capa Cognitiva Controlada</div>
        <div style="font-size: 13.5px; color: #334155 !important; line-height: 1.55;">
          <span class="usta-code">gemini_cliente.py</span> y <span class="usta-code">esquemas.py</span> exigen respuestas JSON validadas con Pydantic y auditan cada cifra redactada frente a los cálculos de pandas.
        </div>
      </div>
      <div style="background: #f8fafc !important; border: 1px solid #e2e8f0; border-top: 4px solid #7c3aed; padding: 16px; border-radius: 10px;">
        <div style="font-weight: 700; font-size: 14.5px; color: #5b21b6 !important; margin-bottom: 6px;">3. Despliegue Cloud-Native</div>
        <div style="font-size: 13.5px; color: #334155 !important; line-height: 1.55;">
          Interfaz web en <b style="color: #0f172a !important;">Gradio</b> empaquetada en contenedor <b style="color: #0f172a !important;">Docker</b> reproducible con entrega continua (CI/CD) desde GitHub hacia Render.
        </div>
      </div>
    </div>
  </div>

</div>
"""

# Guía funcional de pestañas para la vista Inicio
INICIO = """## 🧭 Guía rápida de navegación
| Pestaña | Para qué sirve | ¿Usa Gemini? |
|---|---|---|
| 📁 **Cargar** | Sube un CSV propio (o elige un ejemplo) y la app muestra su perfil, primeras filas y 6 revisiones de calidad. | No (0 cuota) |
| 📊 **Analizar** | Gemini propone de 3 a 5 gráficos; Python los dibuja, calcula las cifras y entrega el código. Luego Gemini interpreta y la app verifica cada número. | Sí (2 consultas) |
| 📈 **Explorar** | Construcción manual de gráficos a la medida con su código Python reproducible para Colab. | No (0 cuota) |
| 💬 **Preguntar** | Chat contextual sobre los datos cargados (hasta 10 preguntas por archivo) con filtro de privacidad activo. | Sí (1 por turno) |

> **Principio rector:** Gemini propone e interpreta; `pandas` calcula y las reglas fijas comprueban. **Gemini nunca recibe las filas crudas del archivo**, únicamente el perfil estadístico y las cifras agregadas."""


def estado_cuota():
    """Devuelve el estado actual de consumo diario de la API de Gemini."""
    return f"🔋 **Cuota diaria disponible:** quedan **{gc.consultas_restantes()}** de **{gc.LIMITE_DIARIO}** consultas (modelo `{gc.MODELO}`)."


def probar_conexion():
    """Hace una consulta corta a Gemini para verificar la clave y el modelo."""
    try:
        r = gc.preguntar("Responde en una sola frase: ¿qué hace un analista de datos?")
        return "✅ Conexión correcta. Gemini respondió:\n" + r.text, estado_cuota()
    except Exception as e:
        return f"❌ No fue posible conectar con Gemini: {e}", estado_cuota()


# Tema visual personalizado con tipografía moderna (Plus Jakarta Sans / Inter)
tema_usta = gr.themes.Soft(
    primary_hue="blue",
    secondary_hue="slate",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "monospace"],
)

# Ensamble principal de la aplicación web en Gradio
with gr.Blocks(title="Analista de datos CSV · USTA", theme=tema_usta) as demo:
    gr.Markdown(
        "# 📊 Analista de datos CSV\n"
        "**Maestría en Ciencia de Datos** · Computación en la Nube · Facultad de Estadística, Universidad Santo Tomás"
    )
    datos = gr.State(None)       # memoria de sesión por usuario: archivo cargado, análisis y chat

    with gr.Tabs():
        # Pestaña 1: Portada institucional del equipo
        with gr.Tab("🎓 Introducción"):
            gr.HTML(INTRODUCCION_HTML)

        # Pestaña 2: Guía de uso, monitoreo de cuota y diagnóstico de API
        with gr.Tab("🏠 Inicio"):
            gr.Markdown(INICIO)
            with gr.Row():
                with gr.Column(scale=1):
                    cuota = gr.Markdown(estado_cuota())
                    boton_prueba = gr.Button("🔌 Probar conexión con Gemini", variant="primary")
                with gr.Column(scale=2):
                    salida_prueba = gr.Textbox(label="Diagnóstico de conexión", lines=3, interactive=False)
            boton_prueba.click(probar_conexion, outputs=[salida_prueba, cuota])

        # Pestañas 3 a 6: Cargar, Analizar, Explorar y Preguntar (conectadas desde analista.py)
        analista.pestanas(datos)

    gr.Markdown(
        "---\n"
        "⚠️ **Aviso de privacidad:** No suba archivos con datos personales o confidenciales reales; aunque la aplicación "
        "enmascara patrones sensibles y solo envía resúmenes estadísticos, en la capa gratuita de Gemini Google puede "
        "utilizar las consultas para mejorar sus servicios.\n\n"
        "*Desarrollado por Jaime Andrés Baquero García, Juan Sebastián López Rivera y Vasty Yineth Olivar Jácome · "
        "USTA 2026.*"
    )
    demo.load(estado_cuota, outputs=cuota)      # actualiza la cuota al abrir la página


if __name__ == "__main__":
    # Render asigna el puerto en la variable PORT; en ejecución local se usa 7860.
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")))
