from os import path, makedirs, remove
from shutil import copy, move
from Functions.Model import train_model
from Functions.AudioRecorder import record_train_audio
from Functions import Variables, Manage_Files
from pydub import AudioSegment
from pandas import DataFrame, read_excel, concat
from PyQt5.QtWidgets import QProgressBar, QFileDialog, QDialog, QLineEdit, QHeaderView, QTableWidget, QTableWidgetItem, QMessageBox, QFrame, QSpacerItem, QSizePolicy, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLabel
from PyQt5.QtCore import Qt, QPoint, pyqtSignal, QThread
from PyQt5.QtGui import QIcon

class TitleBar(QWidget):
    def __init__(self, parent=None):
        super(TitleBar, self).__init__(parent)
        self.setAutoFillBackground(True)
        self.setFixedHeight(30)  # Altura de la barra de título
        self.setStyleSheet("background-color:#1a0000")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(0)

        # Ícono de la barra de título
        self.icon_label = QLabel(self)
        self.icon_label.setPixmap(QIcon('Icons/title_icon.png').pixmap(20, 20))  # Ajusta el tamaño según sea necesario
        layout.addWidget(self.icon_label)

        label = QLabel("Entrenar Modelo", self)
        layout.addWidget(label)

        # Espaciador para empujar los botones a la derecha
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(spacer)

        self.minimizeButton = QPushButton("-", self)
        self.minimizeButton.clicked.connect(parent.showMinimized)
        layout.addWidget(self.minimizeButton)
        self.minimizeButton.setObjectName('title_button')

        self.closeButton = QPushButton("x", self)
        self.closeButton.clicked.connect(parent.close)
        layout.addWidget(self.closeButton)
        self.closeButton.setObjectName('title_button')

class Record_Train_Audio_Thread(QThread):
    finished=pyqtSignal()

    def run(self):
        Variables.audio_train_start=True
        record_train_audio()
        self.finished.emit()

class Train_Audio_Thread(QThread):
    progress=pyqtSignal(int)
    def __init__(self, table):
        super().__init__()
        self.table=table

    def run(self):
        self.progress.emit(0)
        
        # Obtener los datos de la tabla
        data_list = []
        i=0
        for row in range(self.table.rowCount()):
            id=self.table.item(row, 0).text()
            persona = self.table.item(row, 1).text()
            Manage_Files.upload_file(f'Audios\\{Variables.db.usuario}\\{persona}\\{id}', id, persona)
            data = []
            data.append(id)
            data.append(persona)
            data_list.append(data)
            i+=1
        # Crear un DataFrame con los datos de la tabla
        df = DataFrame(data_list, columns=["ID", "Persona"])
        self.progress.emit(10)
            
        # Guardar el DataFrame en un archivo XLSX
        # Leer el archivo Excel existente
        if path.exists('tabla_datos.xlsx'):
            audio_data = read_excel('tabla_datos.xlsx')
        else:
            audio_data = DataFrame(columns=('ID', 'Persona'))
            
        # Concatenar el DataFrame existente con el nuevo DataFrame
        df_actualizado = concat([audio_data, df], ignore_index=True)
        df_actualizado.to_excel('tabla_datos.xlsx', index=False, engine='openpyxl')

        df.to_excel('Ultimos_datos.xlsx', index=False, engine='openpyxl')
        train_model(self.progress)
        Variables.train_audio_paths=[]
        self.progress.emit(100)

class Name_Window(QDialog):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Introduce el nombre del interlocutor')
        self.setGeometry(100, 100, 300, 150)

        layout = QVBoxLayout()
        self.label = QLabel('', self)
        self.line_edit = QLineEdit(self)
        self.accept_button = QPushButton('Aceptar', self)
        self.cancel_button = QPushButton('Cancelar', self)

        self.accept_button.clicked.connect(self.onAccept)
        self.cancel_button.clicked.connect(self.onCancel)

        layout.addWidget(self.label)
        layout.addWidget(self.line_edit)
        layout.addWidget(self.accept_button)
        layout.addWidget(self.cancel_button)

        self.setLayout(layout)
        self.setWindowFlags(Qt.FramelessWindowHint)

    def onAccept(self):
        self.resp=True
        self.name = self.line_edit.text()
        self.close()

    def onCancel(self):
        self.resp=False
        self.close()

class Train_Window(QMainWindow):
    closed_signal = pyqtSignal()
    record_thread=Record_Train_Audio_Thread()

    def closeEvent(self, event):
        # Lógica adicional si es necesario antes de cerrar
        self.closed_signal.emit()
        super().closeEvent(event)

    def __init__(self):
        self.msg_box=QMessageBox()
        self.msg_box.setObjectName("msg_box")
        self.name_window = Name_Window()

        def start_record():
            """
            Inicia la grabación de audio.
            """
            self.record_thread.start()
            self.start_record_button.setDisabled(True)
            self.stop_record_button.setDisabled(False)
            self.import_button.setDisabled(True)
            self.train_model_button.setDisabled(True)
        
        def stop_record():
            """
            Detiene la grabación de audio.
            """
            Variables.audio_train_start=False
        
        def import_audio():
            # Definir los tipos de archivos permitidos
            filetypes = [('Archivos de audio', '*.wav;*.mp3;*.flac;*.m4a; *.ogg')]
            filetypes_str = ';'.join([f"{ext[0]} ({ext[1]})" for ext in filetypes])

            # Ahora usamos la cadena en lugar de la lista directamente
            files_path, ok = QFileDialog.getOpenFileNames(self, "Seleccionar archivos de audio", "", filetypes_str)
            
            if ok:
                # Usar QInputDialog para ingresar el nombre
                self.name_window.label.setText("Introduce el nombre del interlocutor.")
                self.name_window.line_edit.setText("")
                self.name_window.exec_()
                if not path.exists(f"Audios\\{Variables.db.usuario}\\{self.name_window.name}"):
                    makedirs(f"Audios\\{Variables.db.usuario}\\{self.name_window.name}")
                if self.name_window.resp:
                    for paths in files_path:
                        filename, file_extension = path.splitext(paths)
                        if file_extension.lower() not in ['.wav']:
                            audio = AudioSegment.from_file(paths, format=file_extension[1:])
                            audio.export(f'{filename}.wav', format="wav")
                            audio_name=self.copiar_archivo_con_nuevo_nombre(f'{filename}.wav', f"Audios/{Variables.db.usuario}/{self.name_window.name}", self.name_window.name)
                            remove(f'{filename}.wav')
                        else:
                            audio_name=self.copiar_archivo_con_nuevo_nombre(f'{filename}.wav', f"Audios/{Variables.db.usuario}/{self.name_window.name}", self.name_window.name)
                        self.addData(audio_name, self.name_window.name)
        def train():
            if(self.table.rowCount()>0):
                self.start_record_button.setDisabled(True)
                self.stop_record_button.setDisabled(True)
                self.import_button.setDisabled(True)
                self.train_model_button.setDisabled(True)
                self.train_start_thread=Train_Audio_Thread(self.table)
                self.train_start_thread.progress.connect(self.train_progress)
                self.train_start_thread.start()
            else:
                self.msg_box.setIcon(QMessageBox.Information)  # Establece el icono del cuadro de diálogo
                self.msg_box.setText("Primero desbes importar o grabar al menos un audio")  # Establece el texto del mensaje
                self.msg_box.setWindowTitle("Título del Cuadro de Diálogo")  # Establece el título del cuadro de diálogo
                self.msg_box.setWindowFlag(Qt.FramelessWindowHint)
                self.msg_box.exec_()  # Muestra el cuadro de diálogo

        super().__init__()
        self.setWindowTitle('Audio a Texto con PyQt5')
        self.setGeometry(100, 100, 900, 500)
        self.dragging = False
        self.offset = QPoint()

        self.titleBar = TitleBar(self)
        self.setMenuWidget(self.titleBar)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()

        table_area_layout = QVBoxLayout()

        style_menuBar = QFrame()
        style_menuBar.setObjectName("style_menuBar")
        main_layout.addWidget(style_menuBar)
        style_menuBar.setMaximumWidth(200)

        menuBar = QVBoxLayout()

        self.start_record_button = QPushButton('Iniciar')
        menuBar.addWidget(self.start_record_button)

        self.stop_record_button = QPushButton('Detener')
        menuBar.addWidget(self.stop_record_button)
        self.stop_record_button.setDisabled(True)

        self.import_button = QPushButton('Importar')
        menuBar.addWidget(self.import_button)

        self.train_model_button = QPushButton('Entrenar')
        menuBar.addWidget(self.train_model_button)

        menuBar_spacer = QSpacerItem(40, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        menuBar.addItem(menuBar_spacer)

        self.progress_bar=QProgressBar(self)
        #self.progress_bar.setGeometry(20, 100, 260, 30)
        self.progress_bar.setValue(0)
        menuBar.addWidget(self.progress_bar)
        self.progress_bar.setMaximumSize(200, 50)

        style_menuBar.setLayout(menuBar)

        self.table = QTableWidget()
        self.table.setColumnCount(2)  # Define el número de columnas
        self.table.setRowCount(0)  # Inicializa sin filas

        self.table.setHorizontalHeaderLabels(["ID", "Persona"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)

        table_area_layout.addWidget(self.table)

        main_layout.addLayout(menuBar)
        main_layout.addLayout(table_area_layout)

        central_widget.setLayout(main_layout)
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.start_record_button.clicked.connect(start_record)
        self.stop_record_button.clicked.connect(stop_record)
        self.import_button.clicked.connect(import_audio)
        self.train_model_button.clicked.connect(train)
        self.record_thread.finished.connect(self.record_finished)

    def train_progress(self, progress):
        self.progress_bar.setValue(progress)
        if progress==100:
            self.start_record_button.setDisabled(False)
            self.stop_record_button.setDisabled(False)
            self.import_button.setDisabled(False)
            self.train_model_button.setDisabled(False)
            self.table.setRowCount(0)

    def copiar_archivo_con_nuevo_nombre(self, origen, destino, persona):
        # Extraer el nombre base del archivo y su extensión
        nombre_base, extension = path.splitext(path.basename(origen))
        Variables.db.select('audio_name', f"audios WHERE persona_name='{persona}'")

        print(Variables.db.respuesta)
        print(origen)
        print(destino)

        # Directorio de destino
        
        # Nombre inicial del archivo de destino
        nombre_destino = path.basename(origen)
        aux = (nombre_destino,)

        destino_final=path.join(destino, nombre_destino)
        
        # Contador para el sufijo numérico
        contador = 1
        
        # Verificar si el archivo ya existe en el destino
        while path.exists(destino_final) or aux in Variables.db.respuesta:
            # Generar un nuevo nombre con un sufijo numérico incremental
            nombre_destino = f"{nombre_base}_{contador}{extension}"
            aux = (nombre_destino,)
            destino_final = path.join(destino, nombre_destino)
            Variables.db.select('audio_name', f"audios WHERE persona_name='{persona}'")
            contador += 1
            print("Ya existe")
            print(Variables.db.respuesta)
        # Copiar el archivo al destino con el nuevo nombre
        print(origen)
        print(nombre_destino)
        print(destino)
        copy(origen, destino_final)
        return nombre_destino

    def record_finished(self):
        self.name_window.exec_()
        if self.name_window.resp:
            self.addData(f"grabacion{Variables.grabCont}.wav", self.name_window.name)  # Usa el texto ingresado
            Variables.grabCont += 1
        else:
            remove(f"Audios/Audios_Nuevos/grabacion{Variables.grabCont}.wav")
        self.start_record_button.setDisabled(False)
        self.stop_record_button.setDisabled(True)
        self.import_button.setDisabled(False)
        self.train_model_button.setDisabled(False)
        

    def addData(self, id, persona):
        rowPosition = self.table.rowCount()
        self.table.insertRow(rowPosition)
        self.table.setItem(rowPosition, 0, QTableWidgetItem(id))
        self.table.setItem(rowPosition, 1, QTableWidgetItem(persona))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()
        else:
            self.dragging = False

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton and self.dragging:
            self.move(event.globalPos() - self.offset)

    def mouseReleaseEvent(self, event):
        self.dragging = False