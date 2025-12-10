from os import path, makedirs
from array import array
from sys import byteorder
from time import time
from pyaudio import paInt16, PyAudio
from wave import open
from Functions import Variables
from math import sqrt
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

# Configura los parámetros de la grabación
FORMAT = paInt16
CHANNELS = 1
RATE = 44100
CHUNK = 1024
SILENCE_THRESHOLD = 1000 # Umbral de silencio en dBFS
SILENCE_DURATION = 1 # Duración en segundos para considerar silencio

def is_silent(snd_data):
        return max(snd_data) < SILENCE_THRESHOLD

def record_audio():
    output_dir = 'Audios\\Audios_Nuevos'
    if not path.exists(output_dir):
        makedirs(output_dir)
    # Inicializa PyAudio
    audio = PyAudio()
    silence_start = -1
    silence_end = -1
    audio_start = time()
    r = array('h')
    # Abre el flujo de audio para la captura
    stream = audio.open(format=FORMAT, channels=CHANNELS,
                        rate=RATE, input=True,
                        frames_per_buffer=CHUNK)
            
    while Variables.pausar_resumir:
        snd_data = array('h', stream.read(CHUNK))
        if byteorder == 'big':
            snd_data.byteswap()
        r.extend(snd_data)

        silent = is_silent(snd_data)
        if silent:
            if silence_start == -1:
                silence_start = time()
            silence_end = time()
            if silence_end - silence_start >= SILENCE_DURATION:
                # Si se detecta un período de silencio suficientemente largo,
                # verifica si el período de audio capturado es lo suficientemente largo                        
                audio_duration = silence_end - audio_start
                if audio_duration > SILENCE_DURATION + 0.2:
                    # Guarda el segmento de audio en un archivo WAV
                    OUTPUT_FILENAME = f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav"
                    with open(OUTPUT_FILENAME, 'wb') as wf:
                        wf.setnchannels(CHANNELS)
                        wf.setsampwidth(audio.get_sample_size(FORMAT))
                        wf.setframerate(RATE)
                        wf.writeframes(r.tobytes())
                    # Reinicia el contador de archivos
                    Variables.grabCont += 1
                    # Reinicia el búfer de audio y los contadores de tiempo
                    r = array('h')
                    audio_start = time()
                    silence_start = -1
                    silence_end = -1
                else:
                    # Si el período de audio capturado no es lo suficientemente largo,
                    # comienza a grabar un nuevo archivo sin guardar el anterior
                    r = array('h')
                    audio_start = time()
                    silence_start = -1
                    silence_end = -1
        else:
            silence_start = -1
            silence_end = -1

def find_best_silence_thresh(volumen_promedio):
    # Función para ajustar el silence_thresh basado en el volumen promedio
    # Ajustamos el silence_thresh de manera inversa al volumen promedio
    # Esto significa que a mayor volumen promedio, mayor será el silence_thresh
    # Y viceversa, aunque con un límite mínimo y máximo para evitar valores extremos
    
    # Definimos un límite mínimo y máximo para el silence_thresh
    limite_minimo = -60  # dB
    limite_maximo = -30  # dB
    
    # Calculamos el ajuste basado en el volumen promedio
    # Usamos una simple regresión lineal inversa para este propósito
    # Ajuste = VolumenPromedio * coeficiente + intercepto
    # En este caso, usaremos un coeficiente negativo para invertir la relación
    coeficiente = 0.4  # Coeficiente para ajustar la relación inversa
    intercepto = -100   # Intercepción para ajustar el rango de salida
    
    # Calculamos el ajuste
    ajuste = sqrt(volumen_promedio) * coeficiente + intercepto
    print (ajuste)
    
    # Aseguramos que el ajuste esté dentro de los límites mínimos y máximos
    silence_thresh = max(min(ajuste, limite_maximo), limite_minimo)
    
    return silence_thresh

#print(find_best_silence_thresh(24000))
#print(find_best_silence_thresh(10000))

def split_audio_files(audio_files):
    output_path="Audios\\Audio_segments"
    if not path.exists(output_path):
        makedirs(output_path)
    for file in audio_files:
        sound = AudioSegment.from_file(file)
        # Calcular el volumen total del audio
        total_duracion = len(sound)
        volumen_total = sum(abs(p) for p in sound.raw_data)
        # Calcular el volumen promedio
        volumen_promedio = volumen_total / total_duracion
        # Parámetros para detectar silencios
        # Duración mínima de un segmento de audio sin sonido
        min_silence_len = 320  # en milisegundos

        # Sensibilidad para determinar si un segmento es silencioso
        silence_thresh = find_best_silence_thresh(volumen_promedio)  # en decibelios
        # Dividir el audio en segmentos basados en silencios
        chunks=detect_nonsilent(sound, min_silence_len=min_silence_len, silence_thresh=silence_thresh, seek_step=100)
        # Guardar cada segmento en archivos separados
        for inicio, fin in chunks:
            segmento = sound[inicio:fin]
            segmento.export(f"{output_path}\\segmento{Variables.audio_segment_cont}.wav", format="wav")
            Variables.audio_segment_cont+=1

def record_train_audio():
    print(Variables.audio_train_start)
    # Inicializa PyAudio
    audio = PyAudio()
    r = array('h')
    # Abre el flujo de audio para la captura
    stream = audio.open(format=FORMAT, channels=CHANNELS,
                        rate=RATE, input=True,
                        frames_per_buffer=CHUNK)
    while Variables.audio_train_start:
        print(Variables.audio_train_start)
        # little endian, signed short
        snd_data = array('h', stream.read(CHUNK))
        if byteorder == 'big':
            snd_data.byteswap()
        r.extend(snd_data)
    if not path.exists(f"Audios\\Audios_Nuevos"):
        makedirs(f"Audios\\Audios_Nuevos")
    # Guarda el segmento de audio en un archivo WAV
    OUTPUT_FILENAME = f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav"
    with open(OUTPUT_FILENAME, 'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(audio.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(r.tobytes())
    #Agrega la dirección del archivo a la variable que guarda los archivos para entrenamiento
    Variables.train_audio_paths.append(f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav")