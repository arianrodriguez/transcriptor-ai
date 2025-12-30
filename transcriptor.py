import requests
import time

class Transcriptor:
    BASE_URL = "https://api.assemblyai.com"

    def __init__(self, api_key: str):
        self.headers = {
            "authorization": api_key
        }

    def upload_audio(self, file_path: str) -> str:
        print("Subiendo archivo...")
        with open(file_path, 'rb') as audio_file:
            response = requests.post(
                f"{self.BASE_URL}/v2/upload",
                headers=self.headers,
                data=audio_file
            )
        upload_url = response.json()["upload_url"]
        print(f"Upload URL: {upload_url}")
        return upload_url
    
    def request_transcription(self, upload_url: str) -> str:
        data = {
            "audio_url": upload_url,
            "speech_models": ["universal"],
            "language_code": "es",
            "speaker_labels": True
        }

        response = requests.post(
            f"{self.BASE_URL}/v2/transcript",
            json=data,
            headers=self.headers
        )

        transcript_id = response.json()['id']
        return transcript_id
    
    def poll_transcription(self, transcript_id: str) -> dict:
        while True:
            response = requests.get(
                f"{self.BASE_URL}/v2/transcript/{transcript_id}",
                headers=self.headers
            ).json()

            if response["status"] == 'completed':
                print("Transcripción completada.")
                return response
            elif response["status"] == 'error':
                raise Exception(f"Error en la transcripción: {response['error']}")
            else:
                print("Transcripción en progreso... esperando 3 segundos.")
                time.sleep(3)