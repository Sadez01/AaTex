from vosk import Model, KaldiRecognizer
from json import loads
import os
import wave
from Functions import Variables

def transcript_audio(audio_file):
    # Carga el modelo de lenguaje
    if not os.path.exists("vosk-model-small-es-0.42"):
        print("Descargar el modelo de voz desde https://alphacephei.com/vosk/models")
        exit(1)

    model = Model("vosk-model-small-es-0.42")

    # Abre el archivo de audio
    wf = wave.open(audio_file, "rb")

    rec = KaldiRecognizer(model, wf.getframerate())

    while True:
        data = wf.readframes(2000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            pass

    result = loads(rec.FinalResult())
    Variables.text=result['text']
    return "continuar"





















from json import loads
from chardet import detect
from requests import post
from speech_recognition import Recognizer, AudioFile
from Functions import Variables
from pydub import AudioSegment

r = Recognizer()
wit_access_token = "CMMJ67YTTN6ULHKVZDFI3MSESLY3XK7S"


def transcript_audio(audio_file):
    texto=""
    inicio=0
    fin=20000
    sound = AudioSegment.from_file(audio_file)
    duration = len(sound)
    if fin>duration:
        fin=duration
    while duration>=fin:
        segmento=sound[inicio:fin]
        segmento.export("segmento_actual.wav", format="wav")
       # Abre el archivo de audio
        with AudioFile("segmento_actual.wav") as source:
        # Lee el archivo de audio
            audio = r.record(source)
        # Convierte el objeto AudioData a bytes
        audio_bytes = audio.get_wav_data()
        # Configura los headers para la solicitud HTTP
        print(audio_file)
        headers = {'Content-Type': 'audio/wav'}
        headers['Authorization'] = 'Bearer ' + wit_access_token
        # Realiza la solicitud POST a la API de Wit.ai
        resp = post('https://api.wit.ai/speech', headers=headers, data=audio_bytes)
        # Guarda el contenido de la respuesta
        resp= resp.content
        # Detecta la codificación en la que esta la respuesta
        detected_encoding = detect(resp)['encoding']
        # Decodifica la respuesta
        text_json=resp.decode(detected_encoding)
        # Divide la respuesta para poder procesarla como json
        json_objects = text_json.split('\r\n')
        # Obtiene la posisión en la que esta la respuesta final de la API
        size=len(json_objects)-1
        # Guarda la parte donde se encuentra la respuesta
        resp=json_objects[size]
        # So convierte a json
        json_obj = loads(resp)
        # Obtiene el texto
        texto=texto+" "+json_obj['text']
        inicio+=20000
        if fin>duration:
            fin=duration
        else:
            fin+=20000
            duration-=20000
    Variables.text=texto
    return "continuar"