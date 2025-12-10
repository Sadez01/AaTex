from requests import post, get
from Functions import Variables

def upload_file(file_path, filename, name):
    url=Variables.url
    with open(file_path, 'rb') as file:
        if '.wav' in filename:
            Variables.db.insert('audios', 'audio_name, persona_name',  f"'{filename}', '{name}'")
        files = {'file': file}
        response = post(f"{url}/upload/{Variables.db.usuario}/{Variables.db.password}/{name}", files=files)
        return response.text
def download_file(file_name, name):
    url = f'{Variables.url}/download/{Variables.db.usuario}/{Variables.db.password}/{name}/{file_name}'
    response = get(url, stream=True)
    # Verifica si la solicitud fue exitosa
    if response.status_code == 200:
        # Abre el archivo en modo binario para escribir
        with open(file_name, 'wb') as file:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    file.write(chunk)
        print(f"Archivo {file_name} descargado exitosamente.")
    else:
        print(f"Error al descargar el archivo {file_name}.")
# Ejemplo de uso
# Asegúrate de reemplazar 'http://192.168.43.112:5000/' con la URL de tu servidor Flask
#download_file('grabacion1.wav', 'Sas')
#upload_file('grabacion1.wav', 'C:/Descargas/grabacion1.wav')