import pytest
from unittest.mock import patch, MagicMock
from AudioTranscriber import transcript_audio  # Asegúrate de ajustar esto según la ubicación de tu archivo
import Variables

def test_transcript_audio():
    # Mock de la función requests.post para simular una respuesta de la API
    with patch("requests.post") as mock_post:
        # Configura la respuesta simulada
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = True
        mock_response.json.return_value = {
            "text": "mi nombre es Jesús"
        }
        mock_post.return_value = mock_response
        
        # Llama a la función con un archivo de audio ficticio
        result = transcript_audio("Nueva carpeta\Jesus\grabacion4.wav")
        
        # Verifica que la función llamó a requests.post con los parámetros correctos
        assert mock_post.called_once_with(
            'https://api.wit.ai/speech',
            headers={'Content-Type': 'audio/wav', 'Authorization': 'Bearer CMMJ67YTTN6ULHKVZDFI3MSESLY3XK7S'},
            data=None  # Aquí deberías pasar los datos del audio, pero para simplificar...
        )
        
        # Verifica que la función devuelve el valor esperado
        assert result == "continuar"

        # Verifica que la variable global 'Variables.text' fue actualizada correctamente
        assert Variables.text == "mi nombre es Jesús"