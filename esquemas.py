"""
Formularios (esquemas JSON) que Gemini debe llenar en el Analista de datos CSV.

Por qué usamos esquemas Pydantic:
- Obligan a Gemini a responder un JSON estricto con campos y tipos predefinidos en lugar de texto libre.
- Permiten que la app valide automáticamente el plan de gráficos con reglas fijas antes de dibujarlos.
- Facilitan la auditoría matemática al separar la evidencia numérica de las interpretaciones y cautelas.
"""
from pydantic import BaseModel, Field


class Grafico(BaseModel):
    """Especificación individual de una visualización propuesta por Gemini."""
    tipo: str = Field(description="Un tipo exacto: histograma, caja, barras, dispersion, linea o correlacion")
    x: str = Field(description="Nombre exacto de una columna, o vacío si el tipo es correlacion")
    y: str = Field(description="Nombre exacto de otra columna, o vacío si el tipo no la necesita")
    grupo: str = Field(description="Columna categórica para separar por colores o grupos, o vacío")
    por_que: str = Field(description="Qué se espera ver en este gráfico, en una frase")


class PlanAnalisis(BaseModel):
    """Plan completo de análisis exploratorio generado en la primera llamada a Gemini."""
    pregunta_principal: str = Field(description="La pregunta que guía el análisis, en una frase")
    graficos: list[Grafico] = Field(description="De 3 a 5 gráficos que respondan la pregunta")
    preguntas_adicionales: list[str] = Field(description="De 2 a 3 preguntas que se podrían estudiar después")


class Hallazgo(BaseModel):
    """Interpretación individual de un resultado respaldada por métricas calculadas."""
    titulo: str = Field(description="El hallazgo en una frase corta")
    evidencia: str = Field(description="Qué cifra o gráfico lo muestra, con los números del resumen entregado")
    cautela: str = Field(description="Por qué hay que tener cuidado con este hallazgo, en una frase")


class Hallazgos(BaseModel):
    """Reporte final de interpretación generado en la segunda llamada a Gemini."""
    hallazgos: list[Hallazgo] = Field(description="De 3 a 5 hallazgos, del más importante al menos importante")
    limitaciones: list[str] = Field(description="De 2 a 3 limitaciones de los datos o del análisis")
    siguientes_pasos: list[str] = Field(description="De 2 a 3 análisis que convendría hacer después")
