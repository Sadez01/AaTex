import pytest
import os
from unittest.mock import patch, MagicMock
from pydub import AudioSegment
from AudioRecorder import split_audio_files  # Ajusta las importaciones según sea necesario

@pytest.mark.parametrize(
        "sample_audio_path, expected_segments_count",
        [
            ("msg-1001795801046-1884.ogg", 32),
            ("msg-1001795801046-1903.ogg", 42)
        ]
)
def test_split_audio_files(sample_audio_path, expected_segments_count):
    """
    Prueba que split_audio_files divide correctamente un archivo de audio en segmentos.
    """
    
    # Llama a la función con la lista de archivos
    split_audio_files([sample_audio_path])
    
    # Verifica que se crearon los segmentos esperados
    #segments_created = len([f for f in os.listdir("Audios//Audio_segments") if f.endswith(".wav")])
    #assert segments_created == expected_segments_count, "La cantidad de segmentos creados no coincide con lo esperado."
    
    for file in os.listdir("Audios/Audio_segments"):
        assert AudioSegment.from_wav(f"Audios//Audio_segments//{file}").duration_seconds<=20, f"La duración de {file} supera los 20 segundos."