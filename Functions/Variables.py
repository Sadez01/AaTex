from Functions.PosgreDB import Data_Base
from pyaudio import paInt16

db=Data_Base()
pausar_resumir = True
grabCont = 1
transcriptCont = 1
record_state = False
train_record_state = False
last_person = None
audio_train_start = False
train_audio_paths=[]
audio_files_path=[]
name = None
biometria=False
text=""
exception=""
audio_segment_cont=1
internet=True
url='http://127.0.0.1:5000'
# Configura los parámetros de la grabación
format = paInt16
chanels = 1
rate = 44100
chunk = 2048
silence_threshold = 40 # Umbral de silencio en dBFS
silence_duration = 1 * rate // chunk # Duración en segundos para considerar silencio

class Session_Publisher:
    def __init__(self):
        self._subscribers = []

    def subscribe(self, callback):
        self._subscribers.append(callback)

    def notify(self, user):
        for callback in self._subscribers:
            callback(user)

class Session:
    def __init__(self):
        self.publisher = Session_Publisher()
        self._user = None

    def user(self, value):
        if self._user!= value:
            self._user = value
            self.publisher.notify(self._user)

session = Session()