from re import match, search
from Functions import Variables
from PyQt5.QtWidgets import QSpacerItem, QLineEdit, QCheckBox, QSizePolicy, QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QLineEdit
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

        label = QLabel("Crear Cuenta", self)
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

class Create_Account_Window(QMainWindow):
    closed_signal = pyqtSignal()

    def closeEvent(self, event):
        # Lógica adicional si es necesario antes de cerrar
        self.closed_signal.emit()
        super().closeEvent(event)

    def __init__(self):
        self.isOpen = True
        
        def create_account():
            nombre_usuario=self.user_text.text().lower()
            contraseña=self.password_text.text()
            # Resetea todos los valores de db, para evitar complicasiones
            Variables.db.__init__
            if validate_user_name() and validate_password() and validate_confirm_pasword(None) and politics():
                try:
                    Variables.db.create_user(nombre_usuario, contraseña)
                    Variables.db.__init__()
                    self.close()
                    Variables.session.user(Variables.db.usuario)
                except:
                    self.text_label.setText("El usuario ya existe")

        def cancel():
            self.close()

        def toggle_password_visibility():
            state=self.show_password.checkState()
            if state == Qt.Checked:
                self.password_text.setEchoMode(QLineEdit.Normal)
                self.confirm_password_text.setEchoMode(QLineEdit.Normal)
            else:
                self.password_text.setEchoMode(QLineEdit.Password)
                self.confirm_password_text.setEchoMode(QLineEdit.Password)

        def politics():
            state=self.acept_politics.checkState()
            if state == Qt.Checked:
                self.acept_politics.setStyleSheet("color:rgb(255, 131, 131)")
                return True
            else:
                self.acept_politics.setStyleSheet("color:red")
                return False

        # Funciones de Validación
        def validate_user_name():
            nombre_usuario = self.user_text.text().lower()
            # Expresión regular que permite letras, números y puntos, con una longitud de 5 a 10 caracteres
            regex = r'^[a-zA-Z0-9\.]*$'
            if match(regex, nombre_usuario) and 5 <= len(nombre_usuario) <= 10:
                return True
            else:
                return False
            
        def on_user_text_change(event):
            if not validate_user_name():
                self.user_validation_1.setText("5/10")
                self.user_validation_1.setStyleSheet("color:red")
                # Aquí puedes mostrar un mensaje de error o cambiar el color del campo para indicar que el formato es incorrecto
                self.user_text.setStyleSheet("background-color:red")
            else:
                self.user_validation_1.setStyleSheet("color:#1B6907")
                self.user_text.setStyleSheet("background-color:rgb(141, 65, 65)")

        def validate_password():
            contraseña = self.password_text.text()
            # Expresión regular que requiere al menos una letra mayúscula, una letra minúscula, un número y un símbolo
            regex = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[.,*]).{4,8}$'
            if match(regex, contraseña):
                return True
            else:
                return False
            
        def on_password_change(event):
            contraseña = self.password_text.text()
            if not validate_password():
                # Aquí puedes mostrar un mensaje de error o cambiar el color del campo para indicar que el formato es incorrecto
                self.password_text.setStyleSheet("background-color:red")
            else:
                self.password_text.setStyleSheet("background-color:rgb(141, 65, 65)")
             # Verificar presencia de al menos una letra mayúscula
            if not search(r'[A-Z]', contraseña):
                self.password_validation_1.setText("M")
                self.password_validation_1.setStyleSheet("color:red")
            else:
                self.password_validation_1.setText("M")
                self.password_validation_1.setStyleSheet("color:#1B6907")
            # Verificar presencia de al menos una letra minúscula
            if not search(r'[a-z]', contraseña):
                self.password_validation_2.setText("m")
                self.password_validation_2.setStyleSheet("color:red")
            else:
                self.password_validation_2.setText("m")
                self.password_validation_2.setStyleSheet("color:#1B6907")
            # Verificar presencia de al menos un dígito
            if not search(r'\d', contraseña):
                self.password_validation_3.setText("#")
                self.password_validation_3.setStyleSheet("color:red")
            else:
                self.password_validation_3.setText("#")
                self.password_validation_3.setStyleSheet("color:#1B6907")
            # Verificar presencia de al menos un carácter especial (., * )
            if not search(r'[.,*]', contraseña):
                self.password_validation_4.setText("*")
                self.password_validation_4.setStyleSheet("color:red")
            else:
                self.password_validation_4.setText("*")
                self.password_validation_4.setStyleSheet("color:#1B6907")
            # Verificar longitud entre 4 y 8 caracteres
            if len(contraseña) < 4 or len(contraseña) > 8:
                self.password_validation_5.setText("4/8")
                self.password_validation_5.setStyleSheet("color:red")
            else:
                self.password_validation_5.setText("4/8")
                self.password_validation_5.setStyleSheet("color:#1B6907")

        def validate_confirm_pasword(event):
            contraseña = self.password_text.text()
            confirmar_contraseña = self.confirm_password_text.text()
            if contraseña!="":
                if contraseña != confirmar_contraseña:
                    # Cambia el color del campo para indicar que los valores no coinciden
                    self.confirm_password_text.setStyleSheet("background-color:red")
                    self.password_confirm_validation_1.setStyleSheet("color:red")
                    self.password_confirm_validation_1.setText("==")
                    return False
                else:
                    self.confirm_password_text.setStyleSheet("background-color:rgb(141, 65, 65)")
                    self.password_confirm_validation_1.setStyleSheet("color:#1B6907")
                    self.password_confirm_validation_1.setText("==")
                    return True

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

        user_section=QWidget()
        user_section.setStyleSheet("background-color:transparent")
        formulary_content.addWidget(user_section)
        user_section_box=QHBoxLayout()
        
        self.user_validation_1=QLabel("")
        user_section_box.addWidget(self.user_validation_1)
        
        password_label = QLabel("Contraseña")
        formulary_content.addWidget(password_label)

        self.password_text = QLineEdit()
        self.password_text.setEchoMode(QLineEdit.Password)
        formulary_content.addWidget(self.password_text)

        password_section=QWidget()
        password_section.setStyleSheet("background-color:transparent")
        formulary_content.addWidget(password_section)
        password_section_box=QHBoxLayout()

        self.password_validation_1=QLabel("")
        password_section_box.addWidget(self.password_validation_1)
        self.password_validation_2=QLabel("")
        password_section_box.addWidget(self.password_validation_2)
        self.password_validation_3=QLabel("")
        password_section_box.addWidget(self.password_validation_3)
        self.password_validation_4=QLabel("")
        password_section_box.addWidget(self.password_validation_4)
        self.password_validation_5=QLabel("")
        password_section_box.addWidget(self.password_validation_5)
        password_validation_space=QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        password_section_box.addItem(password_validation_space)

        confirm_password_label = QLabel("Confirma la contraseña")
        formulary_content.addWidget(confirm_password_label)

        self.confirm_password_text = QLineEdit()
        self.confirm_password_text.setEchoMode(QLineEdit.Password)
        formulary_content.addWidget(self.confirm_password_text)

        password_confirm_section=QWidget()
        password_confirm_section.setStyleSheet("background-color:transparent")
        formulary_content.addWidget(password_confirm_section)
        password_confirm_section_box=QHBoxLayout()

        self.password_confirm_validation_1=QLabel("")
        password_confirm_section_box.addWidget(self.password_confirm_validation_1)

        self.show_password = QCheckBox("Mostrar contraseña")
        formulary_content.addWidget(self.show_password)

        self.acept_politics = QCheckBox("Aceptar acuerdo de licencia")
        formulary_content.addWidget(self.acept_politics)

        create_account_button = QPushButton('Crear Cuenta')
        formulary_content.addWidget(create_account_button)

        cancel_button = QPushButton('Cancelar')
        formulary_content.addWidget(cancel_button)

        self.text_label = QLabel("")
        formulary_content.addWidget(self.text_label)

        create_account_button.clicked.connect(create_account)
        cancel_button.clicked.connect(cancel)
        self.show_password.stateChanged.connect(toggle_password_visibility)
        self.user_text.textChanged.connect(on_user_text_change)
        self.password_text.textChanged.connect(on_password_change)
        self.confirm_password_text.textChanged.connect(validate_confirm_pasword)

        user_section.setLayout(user_section_box)
        password_section.setLayout(password_section_box)
        password_confirm_section.setLayout(password_confirm_section_box)
        formulary.setLayout(formulary_content)
        main_layout.addWidget(formulary)
        central_widget.setLayout(main_layout)
        self.setWindowFlags(Qt.FramelessWindowHint)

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