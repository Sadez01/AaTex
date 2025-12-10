from os import path, makedirs
from array import array
from sys import byteorder
import numpy as np
from pyaudio import PyAudio
from wave import open
from Functions import Variables
from math import sqrt
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

def record_audio():
    output_dir = 'Audios\\Audios_Nuevos'
    if not path.exists(output_dir):
        makedirs(output_dir)
    # Inicializa PyAudio
    audio = PyAudio()
    frames = []
    silent_frames = 0
    detected_sound=False
    # Abre el flujo de audio para la captura
    stream = audio.open(format=Variables.format, channels=Variables.chanels, 
                        rate=Variables.rate, input=True,
                        frames_per_buffer=Variables.chunk)
            
    while Variables.pausar_resumir:
        data = stream.read(Variables.chunk)
        current_data=np.frombuffer(data, dtype=np.int16)
        frames.append(data)
        print(silent_frames)
        print(Variables.silence_duration)
        print(np.mean(np.abs(current_data)))
        if np.mean(np.abs(current_data)) < Variables.silence_threshold:
            silent_frames+=1
            if silent_frames >= Variables.silence_duration:
                if detected_sound:
                    OUTPUT_FILENAME = f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav"
                    with open(OUTPUT_FILENAME, 'wb') as wf:
                        wf.setnchannels(Variables.chanels)
                        wf.setsampwidth(audio.get_sample_size(Variables.format))
                        wf.setframerate(Variables.rate)
                        wf.writeframes(b''.join(frames))
                    # Reinicia el contador de archivos
                    Variables.grabCont += 1
                    silent_frames=0
                    frames = []
                    detected_sound=False
                else:
                    frames = []
        else:
            detected_sound=True
            silent_frames=0
    stream.stop_stream()
    stream.close()
    audio.terminate()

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
    stream = audio.open(format=Variables.format, channels=Variables.chanels,
                        rate=Variables.rate, input=True,
                        frames_per_buffer=Variables.chunk)
    while Variables.audio_train_start:
        print(Variables.audio_train_start)
        # little endian, signed short
        snd_data = array('h', stream.read(Variables.chunk))
        if byteorder == 'big':
            snd_data.byteswap()
        r.extend(snd_data)
    if not path.exists(f"Audios\\Audios_Nuevos"):
        makedirs(f"Audios\\Audios_Nuevos")
    # Guarda el segmento de audio en un archivo WAV
    OUTPUT_FILENAME = f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav"
    with open(OUTPUT_FILENAME, 'wb') as wf:
        wf.setnchannels(Variables.chanels)
        wf.setsampwidth(audio.get_sample_size(Variables.format))
        wf.setframerate(Variables.rate)
        wf.writeframes(r.tobytes())
    #Agrega la dirección del archivo a la variable que guarda los archivos para entrenamiento
    Variables.train_audio_paths.append(f"Audios\\Audios_Nuevos\\grabacion{Variables.grabCont}.wav")