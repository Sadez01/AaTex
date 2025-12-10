from flask import Flask, request, send_from_directory
from psycopg2 import connect, OperationalError
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'Data' # Cambia esto al directorio donde quieres guardar los archivos

@app.route('/upload/<user>/<password>/<name>', methods=['GET', 'POST'])
def upload_file(user, password, name):
    try:
        conn_str = "dbname='AtoTex_Data_Base' user='{}' password='{}' host='localhost' port='5432'".format(user, password)
        session = connect(conn_str)
    except OperationalError as e:
        print(f"Error al conectar con la base de datos: {e}")
    else:
        session.close()
        directory_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{user}/{name}")
        if request.method == 'POST':
            if not os.path.exists(directory_path):
                os.makedirs(directory_path)
            file = request.files['file']
            filename = file.filename
            file.save(os.path.join(directory_path, filename))

@app.route('/download/<user>/<password>/<name>/<filename>', methods=['GET'])
def download_file(user, password, name, filename):
    try:
        conn_str = "dbname='AtoTex_Data_Base' user='{}' password='{}' host='localhost' port='5432'".format(user, password)
        session = connect(conn_str)
    except OperationalError as e:
        print(f"Error al conectar con la base de datos: {e}")
    else:
        session.close()
        directory_path = os.path.join(app.config['UPLOAD_FOLDER'], user, name)
        file_path = os.path.join(directory_path, filename)
        if os.path.exists(file_path):
            return send_from_directory(directory_path, filename, as_attachment=True)
        else:
            return "Archivo no encontrado", 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)