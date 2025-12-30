from transcriptor import Transcriptor
from interpreter import Interpreter
from dotenv import load_dotenv
import os

load_dotenv()

def save_transcription_to_file(transcription_result: dict, interpreter_result: dict, output_file_path: str):
    utterances = transcription_result.get("utterances", [])
        
    with open(output_file_path, 'w', encoding='utf-8') as f:
        f.write("\n\nAnálisis de la IA:\n")
        f.write(str(interpreter_result) + "\n\n")

        if utterances:
            for turn in utterances:
                speaker = turn['speaker']
                text = turn['text']
                line = f"Speaker {speaker}: {text}\n"
                f.write(line)
        else:
            text = transcription_result.get("text", "")
            f.write(text)
            print(text)
        
    print(f"\nArchivo guardado exitosamente en: {output_file_path}")

transcriptor = Transcriptor(os.getenv("ASSEMBLY_AI_API_KEY"))
interpreter = Interpreter(os.getenv("GEMINI_API_KEY"))

current_directory = os.path.dirname(os.path.abspath(__file__))
audios_file_path = os.path.join(current_directory, 'AUDIOS PESADOS')

output_dir = os.path.join(current_directory, 'TRANSCRIPCIONES')
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

for audio_filename in os.listdir(audios_file_path):
    print(f"\nProcesando archivo de audio: {audio_filename}")
    audio_file_path = os.path.join(audios_file_path, audio_filename)

    output_filename = os.path.splitext(audio_filename)[0] + ".txt"
    output_file_path = os.path.join(output_dir, output_filename)


    upload_url = transcriptor.upload_audio(audio_file_path)
    transcript_id = transcriptor.request_transcription(upload_url)
    try:
        audio_filename_splitted = audio_filename.split("_")
        date = audio_filename_splitted[0]
        cod_commerce = audio_filename_splitted[3]
        ruc = audio_filename_splitted[4].split(".")[0]

        transcription_result = transcriptor.poll_transcription(transcript_id)
        interpreter_result = interpreter.analyze_call(transcription_result.get("text", ""), date, cod_commerce, ruc)

        save_transcription_to_file(transcription_result, interpreter_result, output_file_path)
        print(interpreter_result)
        
    except Exception as e:
        print(f"Error during transcription analysis: {str(e)}")
