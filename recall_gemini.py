from transcriptor import Transcriptor
from interpreter import Interpreter
from dotenv import load_dotenv
import os
import time

load_dotenv()
import os

def save_transcription_to_file(interpreter_result: str, output_file_path: str):
    """
    Reemplaza el encabezado de análisis en un archivo existente por uno nuevo,
    conservando intacta la transcripción del diálogo (desde el primer 'Speaker').
    """
    
    # 1. Verificar si el archivo existe
    if not os.path.exists(output_file_path):
        print(f"Error: El archivo {output_file_path} no fue encontrado.")
        return

    # 2. Leer todo el contenido del archivo con el error
    with open(output_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 3. Buscar el punto de anclaje (La primera vez que alguien habla)
    start_index = -1
    for i, line in enumerate(lines):
        # Buscamos la línea que empieza con "Speaker" (ej: "Speaker A: Hola...")
        if line.strip().startswith("Speaker"):
            start_index = i
            break
    
    # 4. Rescatar la conversación
    conversation_content = ""
    if start_index != -1:
        # Unimos todas las líneas desde el primer Speaker hasta el final
        conversation_content = "".join(lines[start_index:])
    else:
        # Si por alguna razón no encuentra "Speaker", advertimos pero guardamos lo que haya
        # para no perder datos, aunque en tu caso siempre debería haber Speakers.
        print("Advertencia: No se encontró patrón 'Speaker' en el archivo.")
        conversation_content = "".join(lines) # Fallback de seguridad

    # 5. Preparar el nuevo texto (Nuevo Resultado + Conversación antigua)
    new_header = "Análisis de la IA:\n"
    final_text = f"{new_header}{interpreter_result}\n\n{conversation_content}"

    # 6. Sobrescribir el archivo
    with open(output_file_path, 'w', encoding='utf-8') as f:
        f.write(final_text)
        
    print(f"Archivo corregido y actualizado: {output_file_path}")
    



interpreter = Interpreter(os.getenv("GEMINI_API_KEY"))

current_directory = os.path.dirname(os.path.abspath(__file__))
transcriptions_path = os.path.join(current_directory, 'TRANSCRIPCIONES')

output_dir = os.path.join(current_directory, 'TRANSCRIPCIONES')
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

for transcription in os.listdir(transcriptions_path):
    print(f"\nProcesando archivo de transcripción: {transcription}")
    transcription_file_path = os.path.join(transcriptions_path, transcription)
    """
     verificarsi en el archivo de texto tiene un error como el siguiente: 

Análisis de la IA:
Error al analizar la llamada: 429 You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/usage?tab=rate-limit. 
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash
Please retry in 22.419515688s. [links {
  description: "Learn more about Gemini API quotas"
  url: "https://ai.google.dev/gemini-api/docs/rate-limits"
}
    """

    with open(transcription_file_path, 'r', encoding='utf-8') as f:
        transcription_text = f.read()

        if "Error al analizar la llamada" in transcription_text:
            print(f"error encontrado en el archivo de transcripción: {transcription}")

            try:
                audio_filename_splitted = transcription.split("_")
                date = audio_filename_splitted[0]
                cod_commerce = audio_filename_splitted[3]
                ruc = audio_filename_splitted[4].split(".")[0]

                while True:
                    interpreter_result = interpreter.analyze_call(transcription_text, date, cod_commerce, ruc)
                    if "You exceeded your current quota" in interpreter_result:
                        print(f"Quota exceeded error still present for file: {transcription}")
                        print("Waiting for 60 seconds before retrying...")
                        time.sleep(60)
                    else:
                        break


                save_transcription_to_file(interpreter_result, transcription_file_path)
            except Exception as e:
                print(f"Error during transcription analysis: {str(e)}")

            time.sleep(5)  # Pequeña pausa entre archivos para evitar sobrecarga
        