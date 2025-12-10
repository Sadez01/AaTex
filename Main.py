from os import environ, path, listdir, remove, unlink, makedirs
from requests import exceptions
environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
from Functions.AudioRecorder import record_audio, split_audio_files
from Functions.AudioTranscriber import transcript_audio_no_internet, transcript_audio_internet
from IniciarSesion import Login_Window
from ModelTrainInterface import Train_Window
from Functions.Model import prediction
from Functions import Variables
from PyQt5.QtWidgets import QDoubleSpinBox, QGridLayout, QSpinBox, QProgressBar, QFileDialog, QDialog, QMessageBox, QFrame, QSpacerItem, QSizePolicy, QApplication, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QTextEdit
from PyQt5.QtCore import Qt, QPoint, QSize, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon
from sys import argv, exit
from time import sleep
from pyaudio import PyAudio
from numpy import int16, abs, frombuffer, mean

# Carga el archivo de estilos
with open('Styles\\styles.qss', 'r') as f:
    style_sheet = f.read()
    app = QApplication(argv)
    app.setStyleSheet(style_sheet)

class NoiseThread(QThread):
    noise=pyqtSignal(int)
    def run(self):
        self.closed=False
        audio = PyAudio()
        stream = audio.open(format=Variables.format, channels=Variables.chanels, 
                        rate=Variables.rate, input=True,
                        frames_per_buffer=Variables.chunk)
        while not self.closed:
            data = stream.read(Variables.chunk)
            current_data=frombuffer(data, dtype=int16)
            self.noise.emit(int(mean(abs(current_data))))
        stream.stop_stream()
        stream.close()
        audio.terminate()
            
class RecordThread(QThread):
    def run(self):
        record_audio()

class PredictionThread(QThread):
    last_person=None
    person=None
    def __init__(self, audio, type):
        super().__init__()
        self.audio = audio
        self.type = type
    
    def run(self):
        self.last_person=Variables.last_person
        if Variables.biometria:
            self.person=prediction(self.audio, self.type)+": "
            print(self.person)
            if Variables.last_person!=self.person:
                Variables.last_person=self.person
            else:
                if self.person!="Persona desconocida: ":
                    self.person=""
        else:
            self.person='Persona desconocida: '

class TranscriptThread(QThread):
    finished = pyqtSignal(str)
    exception = pyqtSignal(str)
    end = pyqtSignal(bool)
    exception_signal = False

    def run(self):
        self.exception_signal = False
        while Variables.pausar_resumir or Variables.exception=="reintentar":
            audio=f"Audios\\Audios_Nuevos\\grabacion{Variables.transcriptCont}.wav"
            if path.exists(audio):
                try:
                    prediction_thread = PredictionThread(f"grabacion{Variables.transcriptCont}.wav", True)
                    prediction_thread.start() 
                    if Variables.internet:
                        Variables.exception=transcript_audio_internet(audio)
                    else:
                        Variables.exception=transcript_audio_no_internet(audio)
                except exceptions.Timeout:
                    e="El servidor no ha respondido a tiempo."
                    self.exception.emit(str(e))
                    while self.exception_signal==False:
                        sleep(0.1)
                except EOFError:
                    pass
                except Exception:
                    e="Error, revise su conexión a internet."
                    self.exception.emit(str(e))
                    while self.exception_signal==False:
                        sleep(0.1)
                if Variables.exception=="continuar":
                    while prediction_thread.person == None:
                        sleep(0.1)
                    if Variables.text!=" " and Variables.text!="":
                        Variables.text = prediction_thread.person + Variables.text
                        self.finished.emit(Variables.text)
                    else:
                        Variables.last_person=prediction_thread.last_person
                    Variables.transcriptCont+=1
                elif Variables.exception=="cancelar":
                    while prediction_thread.person == None:
                        sleep(0.1)
                    Variables.last_person=prediction_thread.last_person
                    Variables.pausar_resumir=False
                    window.transcript_label.setText("Esperando")
                self.exception_signal=False
            else:
                sleep(0.1)
                self.exception_signal=False
        self.end.emit(False)

class AudioFileTranscriptThread(QThread):
    finished = pyqtSignal(str)
    exception = pyqtSignal(str)
    end = pyqtSignal(bool)
    segment_finished = pyqtSignal(int)
    exception_signal = False
    stop = False

    def run(self):
        self.segment_finished.emit(0)
        self.exception_signal = False
        split_audio_files(Variables.audio_files_path)
        audio_list=listdir("Audios//Audio_segments")
        i=1
        while i<=len(audio_list):
            if self.stop:
                sleep(0.1)
            else:
                try:
                    prediction_thread = PredictionThread(f"segmento{i}.wav", False)
                    prediction_thread.start() 
                    if Variables.internet:
                        Variables.exception = transcript_audio_internet(f"Audios//Audio_segments//segmento{i}.wav")
                    else:
                        Variables.exception = transcript_audio_no_internet(f"Audios//Audio_segments//segmento{i}.wav")
                except exceptions.Timeout:
                    e="El servidor no ha respondido a tiempo."
                    self.exception.emit(str(e))
                    while self.exception_signal==False:
                        sleep(0.1)
                except EOFError:
                    pass
                except Exception:
                    e="El servidor no ha respondido a tiempo."
                    self.exception.emit(str(e))
                    while self.exception_signal==False:
                        sleep(0.1)
                if Variables.exception=="continuar":
                    while prediction_thread.person == None:
                        sleep(0.1)
                    if Variables.text!=" " and Variables.text!="":
                        Variables.text = prediction_thread.person + Variables.text
                        self.finished.emit(Variables.text)
                    else:
                        Variables.last_person=prediction_thread.last_person
                    porcent=i/len(audio_list)*100
                    self.segment_finished.emit(int(porcent))
                    remove(f"Audios//Audio_segments//segmento{i}.wav")
                    i+=1
                elif Variables.exception=="cancelar":
                    while prediction_thread.person == None:
                        sleep(0.1)
                    Variables.last_person=prediction_thread.last_person
                    window.transcript_label.setText("Transcripción en pausa")
                    window.transcript_audio.setText("Resumir")
                    self.stop=True
                self.exception_signal=False
        Variables.audio_files_path=[]
        Variables.audio_segment_cont=1
        self.end.emit(True)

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

        self.label = QLabel("Audio a Texto", self)
        self.label.setPixmap
        layout.addWidget(self.label)

        # Espaciador para empujar los botones a la derecha
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(spacer)

        self.minimizeButton = QPushButton("-", self)
        self.minimizeButton.clicked.connect(parent.showMinimized)
        layout.addWidget(self.minimizeButton)
        self.minimizeButton.setObjectName('title_button')

        self.closeButton = QPushButton("X", self)
        self.closeButton.clicked.connect(parent.close)
        layout.addWidget(self.closeButton)
        self.closeButton.setObjectName('title_button')
    
class RetryCancelDialog(QDialog):
    def __init__(self, message, *args, **kwargs):
        super(RetryCancelDialog, self).__init__(*args, **kwargs)
        self.layout = QVBoxLayout()
        self.label = QLabel(message)
        self.label_time = QLabel("")
        self.label_time.setStyleSheet("text-align: center")
        self.retry_button = QPushButton("Reintentar")
        self.cancel_button = QPushButton("Cancelar")

        self.retry_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.label_time)
        self.layout.addWidget(self.retry_button)
        self.layout.addWidget(self.cancel_button)
        self.setLayout(self.layout)

        self.setWindowFlags(Qt.FramelessWindowHint)

         # Configurar el temporizador para la cuenta regresiva
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateCountdown)
        self.setupCountdown(10)

    def setupCountdown(self, duration):
        """Configura el temporizador para la cuenta regresiva."""
        self.remaining_time = duration
        self.timer.start(1000)  # 1000 ms = 1 segundo

    def updateCountdown(self):
        """Actualiza el QLabel con el tiempo restante."""
        self.remaining_time -= 1
        if self.remaining_time >= 0:
            self.label_time.setText(f"({self.remaining_time})")
        else:
            self.timer.stop()  # Detiene el temporizador
            self.accept()  # Cierra la ventana como aceptada

class ConfigWindow(QMainWindow):
    closed_signal=pyqtSignal()
    noise_thread=NoiseThread()

    def closeEvent(self, event):
        # Lógica adicional si es necesario antes de cerrar
        self.closed_signal.emit()
        super().closeEvent(event)

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Configuración')
        self.setGeometry(100, 100, 320, 200)
        self.dragging = False
        self.offset = QPoint()

        self.titleBar = TitleBar(self)
        self.setMenuWidget(self.titleBar)
        self.titleBar.label.setText('Configuración')

        main_widget=QWidget()
        self.setCentralWidget(main_widget)

        main_layout=QVBoxLayout()
        main_widget.setLayout(main_layout)

        style_menuBar = QFrame()
        style_menuBar.setObjectName("style_menuBar")
        main_layout.addWidget(style_menuBar)

        layout=QVBoxLayout()
        style_menuBar.setLayout(layout)
        sound_frame=QWidget()
        sound_frame.setStyleSheet("background-color:transparent")
        layout.addWidget(sound_frame)
        sound_layout=QHBoxLayout()
        sound_frame.setLayout(sound_layout)
        sound_label=QLabel('Ruido')
        sound_layout.addWidget(sound_label)
        progress_widget=QWidget()
        progress_widget.setStyleSheet("background-color:transparent")
        sound_layout.addWidget(progress_widget)
        progress_layout = QGridLayout(progress_widget)
        self.noise_level_bar = QProgressBar(self)
        self.noise_level_bar.setMinimum(0)
        self.noise_level_bar.setMaximum(120)  # Asume un rango de 0 a 100 para la visualización
        self.noise_level_bar.setTextVisible(False)
        progress_layout.addWidget(self.noise_level_bar, 0, 0)
        progress_layout.setAlignment(Qt.AlignCenter)
        noise_label=QLabel("  20|  40|  60|  80| 100| 120")
        progress_layout.addWidget(noise_label, 0, 0)
        noise_label.setGeometry(100,100,100,100)
        silent_thres_frame=QWidget()
        silent_thres_frame.setStyleSheet("background-color:transparent")
        layout.addWidget(silent_thres_frame)
        silent_thres_layout=QHBoxLayout()
        silent_thres_frame.setLayout(silent_thres_layout)
        silent_thres_button=QPushButton('Umbral de silencio')
        style="""
            QPushButton {
                background-color: rgb(75, 0, 0);
                color: rgb(255, 180, 180);
                font-size: 10pt;
                font-weight: bold;
                font-family: Verdana, Geneva, Tahoma, sans-serif;
                border-style: outset;
                border-color: rgb(100, 0, 0);
                border-width: 2px;
                border-radius: 10px;
                padding: 10px;
                width: 150px;
            }

            QPushButton:hover {
                background-color: rgb(165, 1, 1);
            }

            QPushButton:pressed {
                border-style: inset;
                background-color: rgb(255, 32, 32);
            }
        """
        silent_thres_button.setStyleSheet(style)
        silent_thres_layout.addWidget(silent_thres_button)
        self.silent_thres=QSpinBox()
        self.silent_thres.setRange(0, 120)
        self.silent_thres.setValue(40)
        silent_thres_layout.addWidget(self.silent_thres)
        silent_duration_frame=QWidget()
        silent_duration_frame.setStyleSheet("background-color:transparent")
        layout.addWidget(silent_duration_frame)
        silent_duration_layout=QHBoxLayout()
        silent_duration_frame.setLayout(silent_duration_layout)
        silent_duration_button=QPushButton("Silencio mínimo")
        silent_duration_button.setStyleSheet(style)
        silent_duration_layout.addWidget(silent_duration_button)
        self.silent_duration=QDoubleSpinBox()
        self.silent_duration.setMaximum(4.9)
        self.silent_duration.setMinimum(0.1)
        self.silent_duration.setSingleStep(0.1)
        self.silent_duration.setDecimals(1)
        self.silent_duration.setValue(1)
        silent_duration_layout.addWidget(self.silent_duration)

        main_layout.addWidget(style_menuBar)

        self.setWindowFlags(Qt.FramelessWindowHint)

        self.noise_thread.noise.connect(self.update_noise_level_bar)
        silent_thres_button.pressed.connect(self.update_silent_thres)
        silent_duration_button.pressed.connect(self.update_silent_duration)

    def update_silent_thres(self):
        Variables.silence_threshold=self.silent_thres.value()

    def update_silent_duration(self):
        Variables.silence_duration=self.silent_duration.value() * Variables.rate // Variables.chunk

    def update_noise_level_bar(self, noise):
        """
        Actualiza la barra de progreso horizontal con el nivel de ruido.

        Args:
            level (float): El nivel de ruido captado.
        """
        if noise>120:
            noise=120
        self.noise_level_bar.setValue(noise)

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

class MainWindow(QMainWindow):
    closed_signal = pyqtSignal()
    if not path.exists("Audios//Audio_segments"):
        makedirs("Audios//Audio_segments")
    if not path.exists("Audios//Audios_nuevos"):
        makedirs("Audios//Audios_nuevos")

    def closeEvent(self, event):
        self.closed_signal.emit()
        super().closeEvent(event)

    def __init__(self):
        self.msg_box=QMessageBox()
        self.msg_box.setObjectName("msg_box")
        self.login = Login_Window()
        self.login.setWindowIcon(QIcon('Icons/icon.png'))
        self.train_window = Train_Window()
        self.train_window.setWindowIcon(QIcon('Icons/icon.png'))
        self.config_window=ConfigWindow()
        self.config_window.setWindowIcon(QIcon('Icons/icon.png'))
        self.delete_files_in_folder("Audios\\Audios_Nuevos")
        self.delete_files_in_folder("Audios\\Audio_segments")

        def login_logout():
            """
            Inicia o cierra la sesión del usuario.
            """
            try:
                if Variables.db.usuario:
                    Variables.db.close_session()
                    Variables.session.user(Variables.db.usuario)
                    self.onClose()
                else:
                    self.login.text_label.setText("")
                    self.login.show()
                    self.setEnabled(False)
            except:
                self.msg_box.setIcon(QMessageBox.Information)  # Establece el icono del cuadro de diálogo
                self.msg_box.setText("No se pudo conectar con el servidor, revise su conexión a internet")  # Establece el texto del mensaje
                self.msg_box.setWindowTitle("Título del Cuadro de Diálogo")  # Establece el título del cuadro de diálogo
                self.msg_box.setWindowFlag(Qt.FramelessWindowHint)
                self.msg_box.exec_()  # Muestra el cuadro de diálogo

        def start_record():
            """
            Inicia la grabación de audio.
            """
            self.start_button.setDisabled(True)
            self.transcript_audio.setDisabled(True)
            self.train_button.setDisabled(True)
            self.login_button.setDisabled(True)
            self.config_button.setDisabled(True)
            self.transcript_label.setText("Transcribiendo")
            Variables.pausar_resumir=True
            self.record.start()
            self.transcript.start()
                    
        
        def stop_record():
            """
            Detiene la grabación de audio.
            """
            if Variables.pausar_resumir:
                Variables.pausar_resumir=False
                self.transcript_label.setText("Esperando")

        def train_model():
            """
            Abre la interfaz para entrenar el modelo de reconocimiento de voz.
            """
            self.train_window.show()
            self.setDisabled(True)

        def transcript_audio_file():
            if listdir("Audios//Audio_segments")==[]:
                # Definir los tipos de archivos permitidos
                filetypes = [('Archivos de audio', '*.wav;*.mp3;*.flac;*.m4a;*.ogg')]
                filetypes_str = ';'.join([f"{ext[0]} ({ext[1]})" for ext in filetypes])

                # Ahora usamos la cadena en lugar de la lista directamente
                Variables.audio_files_path, ok = QFileDialog.getOpenFileNames(self, "Seleccionar archivos de audio", "", filetypes_str)
                if ok:
                    window.transcript_label.setText("Transcribiendo")
                    self.start_button.setDisabled(True)
                    self.stop_button.setDisabled(True)
                    self.train_button.setDisabled(True)
                    self.login_button.setDisabled(True)
                    self.transcript_audio.setText("Pausar")
                    self.check_button.setDisabled(True)
                    self.config_button.setDisabled(True)
                    self.audio_file_transcript.start()
                    self.audio_file_transcript.stop=False
            else:
                if self.audio_file_transcript.stop:
                    self.transcript_audio.setText("Pausar")
                    self.audio_file_transcript.stop=False
                else:
                    window.transcript_label.setText("Transcripción en pausa")
                    self.transcript_audio.setText("Resumir")
                    self.audio_file_transcript.stop=True
                    
        super().__init__()
        # Suscribirse a los cambios
        Variables.session.publisher.subscribe(self.update_button)

        self.setWindowTitle('Audio a Texto')
        self.setGeometry(100, 100, 900, 500)
        self.dragging = False
        self.offset = QPoint()

        self.titleBar = TitleBar(self)
        self.setMenuWidget(self.titleBar)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()

        text_area_layout = QVBoxLayout()

        style_menuBar = QFrame()
        style_menuBar.setObjectName("style_menuBar")
        main_layout.addWidget(style_menuBar)
        style_menuBar.setMaximumWidth(200)

        menuBar = QVBoxLayout()


        # Crear un QHBoxLayout para el botón "Iniciar Sesión"
        login_layout = QHBoxLayout()

        self.transcript_label=QLabel("Esperando")
        login_layout.addWidget(self.transcript_label)

        # Agregar un QSpacerItem para empujar el botón hacia la derecha
        login_spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        login_layout.addItem(login_spacer)

        self.login_name = QLabel('')
        login_layout.addWidget(self.login_name)

        # Configurar el botón "Iniciar Sesión" con un tamaño fijo
        self.login_button = QPushButton('Iniciar Sesión')
        self.login_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.login_button.setMaximumSize(150, 50)  # Ancho máximo y alto máximo
        login_layout.addWidget(self.login_button)

        # Configurar el botón "Iniciar Sesión" con un tamaño fijo
        self.config_button = QPushButton('')
        self.config_button.setStyleSheet("""
            QPushButton {
                background-color: rgb(75, 0, 0);
                color: rgb(255, 180, 180);
                image: url('Icons/configure.png');
                border-style: outset;
                border-color: transparent;
                border-width: 2px;
                border-radius: 10px;
                padding: 1px;
                width: 150px;
            }

            QPushButton:hover {
                background-color: rgb(165, 1, 1);
                image: url('Icons/configure_hovered.png');
            }

            QPushButton:pressed {
                background-color: rgb(255, 32, 32);
                image: url('Icons/configure_pressed.png');
            }
            QPushButton:disabled {
                background-color: rgba(54, 28, 28, 0.5);
                image: url('Icons/configure_disabled.png');
            }
        """)
        self.config_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.config_button.setMaximumSize(30, 30)  # Ancho máximo y alto máximo
        login_layout.addWidget(self.config_button)


        text_area_layout.addLayout(login_layout)

        self.start_button = QPushButton('Comenzar')
        menuBar.addWidget(self.start_button)

        self.stop_button = QPushButton('Detener')
        menuBar.addWidget(self.stop_button)

        self.train_button = QPushButton('Entrenar Modelo')
        self.train_button.setEnabled(False)  # Deshabilita el botón inicialmente
        menuBar.addWidget(self.train_button)

        self.transcript_audio = QPushButton('Transcribir Audio')
        menuBar.addWidget(self.transcript_audio)

        menuBar_spacer = QSpacerItem(40, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        menuBar.addItem(menuBar_spacer)

        self.check_button_internet = QPushButton("Internet")
        self.check_button_internet.setObjectName('check_button')
        menuBar.addWidget(self.check_button_internet)

        self.check_button = QPushButton("Reconocimiento")
        self.check_button.setObjectName('check_button')
        self.check_button.setEnabled(False)
        menuBar.addWidget(self.check_button)

        self.progress_bar=QProgressBar(self)
        self.progress_bar.setValue(0)
        menuBar.addWidget(self.progress_bar)
        self.progress_bar.setMaximumSize(200, 50)

        # Mostrar la barra de progreso
        self.show()

        style_menuBar.setLayout(menuBar)

        self.text_area = QTextEdit()
        text_area_layout.addWidget(self.text_area)

        main_layout.addLayout(menuBar)
        main_layout.addLayout(text_area_layout)

        central_widget.setLayout(main_layout)
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.login_button.clicked.connect(login_logout)
        self.config_button.clicked.connect(self.open_config)
        self.start_button.clicked.connect(start_record)
        self.stop_button.clicked.connect(stop_record)
        self.train_button.clicked.connect(train_model)
        self.transcript_audio.clicked.connect(transcript_audio_file)
        self.check_button.setIcon(QIcon('Icons\\unchecked.png'))
        self.check_button_internet.setIcon(QIcon('Icons\\checked.png'))
        size = QSize(40, 30)
        self.check_button.setIconSize(size)
        self.check_button_internet.setIconSize(size)
        self.check_button.clicked.connect(self.toggle_check_button)
        self.check_button_internet.clicked.connect(self.toggle_check_button_internet)
        self.login.closed_signal.connect(self.enable)
        self.config_window.closed_signal.connect(self.enable)
        self.train_window.closed_signal.connect(self.enable)
        self.closed_signal.connect(self.onClose)
        
        # Hilos
        self.record = RecordThread()
        self.transcript = TranscriptThread()
        self.transcript.finished.connect(self.update_text)
        self.transcript.exception.connect(self.showDialogOnError)
        self.transcript.end.connect(self.audio_transcript_thread_finished)
        self.audio_file_transcript=AudioFileTranscriptThread()
        self.audio_file_transcript.finished.connect(self.update_text)
        self.audio_file_transcript.exception.connect(self.showDialogOnError)
        self.audio_file_transcript.end.connect(self.audio_transcript_thread_finished)
        self.audio_file_transcript.segment_finished.connect(self.update_progress_bar)

    def open_config(self):
        self.config_window.show()
        self.config_window.noise_thread.start()
        self.setEnabled(False)


    def update_progress_bar(self, progres):
        self.progress_bar.setValue(progres)

    def audio_transcript_thread_finished(self, audio):
        self.login_button.setDisabled(False)
        self.start_button.setDisabled(False)
        self.config_button.setDisabled(False)
        if Variables.db.usuario:
            self.train_button.setDisabled(False)
            self.check_button.setDisabled(False)
        if audio:
            self.transcript_label.setText("Esperando")
            self.stop_button.setDisabled(False)
            self.transcript_audio.setText("Transcribir Audio")
        else:
            self.transcript_audio.setDisabled(False)

    def showDialogOnError(self, error_message):
        dialog = RetryCancelDialog(error_message + "\n¿Desea reintentar?")
        result = dialog.exec_()
        if result == QDialog.Accepted:
            Variables.exception="reintentar"
            # Lógica para reintentar
        elif result == QDialog.Rejected:
            Variables.exception="cancelar"
        self.transcript.exception_signal=True
        self.audio_file_transcript.exception_signal=True

    def onClose(self):
        if path.exists("log.txt"):
            remove("log.txt")
        if path.exists("label_encoder.pkl"):
            remove("label_encoder.pkl")
        if path.exists("modelo.keras"):
            remove("modelo.keras")
        if path.exists("tabla_datos.xlsx"):
            remove("tabla_datos.xlsx")
        if path.exists("Ultimos_datos.xlsx"):
            remove("Ultimos_datos.xlsx")
        if path.exists("segmento_actual.wav"):
            remove("segmento_actual.wav")

    def enable(self):
        self.setEnabled(True)
        self.train_window.table.setRowCount(0)
        self.login.user_text.setText("")
        self.login.password_text.setText("")
        self.login.text_label.setText("")
        self.config_window.noise_thread.closed=True
        Variables.train_audio_paths=[]

    def delete_files_in_folder(self, folder_path):
        try:
            for filename in listdir(folder_path):
                file_path = path.join(folder_path, filename)
                try:
                    if path.isfile(file_path) or path.islink(file_path):
                        unlink(file_path)
                    elif path.isdir(file_path):
                        remove(file_path)
                except Exception:
                    pass
        except Exception:
            pass
    
    def toggle_check_button_internet(self):
        print(Variables.internet)
        if Variables.internet:
            self.check_button_internet.setIcon(QIcon('Icons\\unchecked.png'))
            Variables.internet=False
        else:
            self.check_button_internet.setIcon(QIcon('Icons\\checked.png'))
            Variables.internet=True

    def toggle_check_button(self):
        if not path.exists("modelo.keras"):
            self.msg_box.setIcon(QMessageBox.Information)  # Establece el icono del cuadro de diálogo
            self.msg_box.setText("Aún no has entrenado el modelo")  # Establece el texto del mensaje
            self.msg_box.setWindowTitle("Título del Cuadro de Diálogo")  # Establece el título del cuadro de diálogo
            self.msg_box.setWindowFlag(Qt.FramelessWindowHint)
            self.msg_box.exec_()  # Muestra el cuadro de diálogo
        else:
            if not Variables.biometria:
                self.check_button.setIcon(QIcon('Icons\\checked.png'))
                Variables.biometria=True
            else:
                self.check_button.setIcon(QIcon('Icons\\unchecked.png'))
                Variables.biometria=False
    
    def update_text(self, new_text):
        """
        Actualiza el texto en la interfaz gráfica.
        
        Args:
            new_text (str): El texto a insertar.
        """
        self.text_area.append(new_text)

    def update_button(self, user):
        if user:
            self.login_button.setText("Cerrar Sessión")
            self.train_button.setEnabled(True)
            self.check_button.setEnabled(True)
            self.login_name.setText(user)
        else:
            self.login_button.setText("Iniciar Sessión")
            self.train_button.setEnabled(False)
            self.check_button.setIcon(QIcon('Icons\\unchecked.png'))
            Variables.biometria=False
            self.check_button.setEnabled(False)
            self.login_name.setText("")
        print(Variables.db.usuario)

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

if __name__ == "__main__":
    window = MainWindow()
    window.setWindowIcon(QIcon('Icons/icon.png'))  
    window.show()
    exit(app.exec_())
