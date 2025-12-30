from typing import Dict, Optional
import json
import google.generativeai as genai

class Interpreter:
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        genai.configure(api_key=api_key)

        self.generation_config = {
            "temperature": 0.1,
            "response_mime_type": "application/json"
        }

        self.model = genai.GenerativeModel(
            model_name=model_name,
            generation_config=self.generation_config,
            system_instruction=(
                "Eres un auditor experto de calidad en un call center de ventas de Niubiz (antes VisaNet) o de Vendemás. Tu trabajo es analizar las transcripciones de audio y determinar si hubo una afiliación exitosa o no"
            )
        )
    
    def build_prompt(self, transcription: str) -> str:
        return f"""
        # INSTRUCCIONES
        Analiza la siguiente transcripción de una llamada entre un vendedor y un cliente.
        
        # CONTEXTO DE NEGOCIO
        - La empresa se llama "Niubiz" o "VendeMás".
        - En la transcripción, el audio a texto puede haber escrito erróneamente: "Newbie", "Nubis", "Vende mas", "New biz". Interprétalos como Niubiz o Vendemás.
        - Busca intenciones claras de compra, aceptación de términos o cierre de venta.

        # TAREA
        1. Determina el veredicto de la llamada (AFILIADO, NO AFILIADO, REPORTADO A OTRA ÁREA TÉCNICA, VENTA CAÍDA, SIN INFORMACION EXACTA, o el que creas conveniente que resuma toda la llamada final en una, dos o tres palabras finales).
        2. Extrae los datos clave si están presentes (RUC, Código de Comercio, Fecha mencionada, Celular) del cliente.
        3. Si un dato no se encuentra, devuélvelo como "No encontrado".

        # TRANSCRIPCIÓN A ANALIZAR:
        "{transcription}"

        # FORMATO DE RESPUESTA REQUERIDO (JSON)
        Responde ÚNICAMENTE con un objeto JSON con estas claves:
        {{
            "veredicto": "AFILIADO EN LLAMADA | NO AFILIADO EN LLAMADA | FALTA INFORMACIÓN | VENTA CAÍDA",
            "ruc": "string o 'No encontrado'",
            "codigo_comercio": "string o 'No encontrado'",
            "fecha": "Mes/Año o 'No encontrado'",
            "celular": "string o 'No encontrado'"
        }}
        """
    
    def analyze_call(self, transcription_text: str, date: str, cod_commerce: str, ruc: str) -> str:
        try:
            prompt = self.build_prompt(transcription_text)
            response = self.model.generate_content(contents=prompt)

            data = json.loads(response.text)

            linea_resultado = (
                f"{data['veredicto']} | "
                f"RUC: {ruc} | "
                f"COMERCIO: {cod_commerce} | "
                f"FECHA: {date} | "
                f"CEL: {data['celular']}"
            )
            return linea_resultado
        except Exception as e:
            return f"Error al analizar la llamada: {str(e)}"