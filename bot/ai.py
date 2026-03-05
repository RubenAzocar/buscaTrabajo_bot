"""
Utilidades de IA para adaptación de CV y análisis de keywords (ATS Friendly)
"""

import logging
import google.generativeai as genai
from . import config

logger = logging.getLogger(__name__)

class AIAdapter:
    def __init__(self):
        self.api_key = config.GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
            logger.warning("GEMINI_API_KEY no configurada. La funcionalidad de IA estará desactivada.")

    def adapt_cv(self, cv_text: str, job_description: str) -> str:
        """
        Adapta el CV a la descripción del trabajo resaltando keywords para filtros ATS e IA.
        """
        if not self.model:
            return "Error: API Key de Google Gemini no configurada."

        prompt = f"""
        Actúa como un experto en reclutamiento y sistemas de filtrado ATS (Applicant Tracking Systems).

        Tengo el siguiente currículum base:
        ---
        {cv_text}
        ---

        Y esta es la descripción de una oferta de trabajo:
        ---
        {job_description}
        ---

        POR FAVOR, REALIZA LAS SIGUIENTES TAREAS:
        1. Identifica las 10 "Palabras Clave" (Keywords) más importantes de la oferta de trabajo que los filtros de IA y ATS buscarán.
        2. Adapta mi currículum base para que sea más competitivo para esta oferta específica, integrando de forma natural esas palabras clave.
        3. Mantén la verdad sobre mi experiencia pero usa la terminología que la empresa está buscando.
        4. Devuelve el resultado en formato Markdown, con una sección de "Keywords Identificadas" al principio, seguida del "Currículum Adaptado".

        IMPORTANTE: El lenguaje de respuesta debe ser el mismo que el del currículum original.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error al generar contenido con Gemini: {str(e)}")
            return f"Error procesando la solicitud con IA: {str(e)}"

    def extract_keywords(self, job_description: str) -> list:
        """
        Extrae solo las palabras clave más relevantes para pasar filtros ATS.
        """
        if not self.model:
            return ["IA desactivada"]

        prompt = f"""
        Extract the top 15 most important skills and keywords from this job description that an ATS filter would prioritize.
        Return them as a comma-separated list.

        Job Description:
        {job_description}
        """

        try:
            response = self.model.generate_content(prompt)
            return [k.strip() for k in response.text.split(",")]
        except Exception:
            return []
