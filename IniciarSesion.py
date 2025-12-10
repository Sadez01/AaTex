from Functions import Variables, Manage_Files
from CrearCuenta import Create_Account_Window
from PyQt5.QtWidgets import QLineEdit, QCheckBox, QSizePolicy, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QLineEdit
from PyQt5.QtCore import Qt, QPoint, pyqtSignal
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

        label = QLabel("Iniciar Sesión", self)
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

class Login_Window(QMainWindow):
    closed_signal = pyqtSignal()

    def closeEvent(self, event):
        # Lógica adicional si es necesario antes de cerrar
        self.closed_signal.emit()
        super().closeEvent(event)

    def __init__(self):
        self.create_account_window=Create_Account_Window()
        self.create_account_window.setWindowIcon(QIcon('Icons/icon.png'))
        
        def start_session():
            nombre_usuario=self.user_text.text().lower()
            contraseña=self.password_text.text()
            # Resetea todos los valores de db, para evitar complicasiones
            Variables.db.__init__
            # Realiza el inicio de sesion. Si es exitoso Variables.db.respuesta="Inicio existoso", si no "Credenciales incorrectas"
            Variables.db.iniciar_Sesion(nombre_usuario, contraseña)
            if Variables.db.respuesta=="Inicio exitoso":
                try:
                    Manage_Files.download_file("log.txt", "Files")
                    Manage_Files.download_file("modelo.keras", "Files")
                    Manage_Files.download_file("tabla_datos.xlsx", "Files")
                    Manage_Files.download_file("label_encoder.pkl", "Files")
                    Variables.session.user(Variables.db.usuario)
                    self.text_label.setText(Variables.db.respuesta)
                    self.close()
                except Exception:
                    self.text_label.setText("No se pudo conectar con el servidor")
            else:
                self.text_label.setText(Variables.db.respuesta)

        def create_account():
            self.hide()
            self.create_account_window.show()

        def cancel():
            self.close()

        def toggle_password_visibility():
            state=self.show_password.checkState()
            if state == Qt.Checked:
                self.password_text.setEchoMode(QLineEdit.Normal)
            else:
                self.password_text.setEchoMode(QLineEdit.Password)

        super().__init__()
        self.setWindowTitle('Audio a Texto')
        self.setGeometry(500, 200, 300, 400)
        self.dragging = False
        self.offset = QPoint()

        self.titleBar = TitleBar(self)
        self.setMenuWidget(self.titleBar)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        formulary=QWidget()
        formulary.setObjectName("formulary")
        formulary_content=QVBoxLayout()

        user_label = QLabel("Usuario")
        formulary_content.addWidget(user_label)

        self.user_text = QLineEdit()
        formulary_content.addWidget(self.user_text)

        password_label = QLabel("Contraseña")
        formulary_content.addWidget(password_label)

        self.password_text = QLineEdit()
        self.password_text.setEchoMode(QLineEdit.Password)
        formulary_content.addWidget(self.password_text)

        self.show_password = QCheckBox("Mostrar contraseña")
        formulary_content.addWidget(self.show_password)

        # Configurar el botón "Iniciar Sesión" con un tamaño fijo
        login_button = QPushButton('Iniciar Sesión')
        login_button.setStyleSheet('width: max-content')
        formulary_content.addWidget(login_button)

        create_account_button = QPushButton('Crear Cuenta')
        formulary_content.addWidget(create_account_button)

        cancel_button = QPushButton('Cancelar')
        formulary_content.addWidget(cancel_button)

        self.text_label = QLabel("")
        formulary_content.addWidget(self.text_label)

        login_button.clicked.connect(start_session)
        create_account_button.clicked.connect(create_account)
        cancel_button.clicked.connect(cancel)
        self.show_password.stateChanged.connect(toggle_password_visibility)
        self.create_account_window.closed_signal.connect(self.enable)


        formulary.setLayout(formulary_content)
        main_layout.addWidget(formulary)
        central_widget.setLayout(main_layout)
        self.setWindowFlags(Qt.FramelessWindowHint)

    def enable(self):
        self.close()
        self.create_account_window.user_text.setText("")
        self.create_account_window.user_text.setStyleSheet("background-color:#813a3a")
        self.create_account_window.user_validation_1.setText("")
        self.create_account_window.password_text.setText("")
        self.create_account_window.password_text.setStyleSheet("background-color:#813a3a")
        self.create_account_window.password_validation_1.setText("")
        self.create_account_window.password_validation_2.setText("")
        self.create_account_window.password_validation_3.setText("")
        self.create_account_window.password_validation_4.setText("")
        self.create_account_window.password_validation_5.setText("")
        self.create_account_window.confirm_password_text.setText("")
        self.create_account_window.confirm_password_text.setStyleSheet("background-color:#813a3a")
        self.create_account_window.password_confirm_validation_1.setText("")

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