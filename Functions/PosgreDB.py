from psycopg2 import connect

class Data_Base:
    usuario=None
    password=None
    respuesta=None

    def __init__(self) -> None:
        self.usuario = self.usuario
        self.respuesta = None

    def iniciar_Sesion(self, name, password):
        try:
            self.session = connect(
                user=name,
                password=password,
                host='127.0.0.1',
                port='5432',
                database='AtoTex_Data_Base'
            )
            self.respuesta="Inicio exitoso"
            self.cursor=self.session.cursor()
            self.usuario = name
            self.password = password
        except Exception:
            self.respuesta = "Credenciales incorrectas"

    # Consultas
    def create_user(self, name, password):
        session = connect(
            user='admin',
            password='0112',
            host='127.0.0.1',
            port='5432',
            database='AtoTex_Data_Base'
        )
        consult = "CREATE ROLE "+f'"{name}"'+f" WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE INHERIT NOREPLICATION CONNECTION LIMIT -1 PASSWORD '{password}';"
        cursor = session.cursor()
        cursor.execute(consult)
        session.commit()
        consult = f'GRANT "AtoTex_Data_Base_User" TO {name};'
        cursor.execute(consult)
        session.commit()
        cursor.close()
        session.close()
        self.iniciar_Sesion(name, password)
    
    def select(self, value, table):
        consult = f'SELECT {value} FROM {table}'
        self.cursor.execute(consult)
        respuesta = self.cursor.fetchall()
        self.respuesta = respuesta


    # Insertar datos
    def insert(self, table, columns, values):
        consult=None
        # Preparar la consulta SQL de inserción
        print(table)
        print(columns)
        print(values)
        if table=='personas':
            consult = f"INSERT INTO {table} ({columns}, usuario) VALUES ({values}, '{self.usuario}')"
        elif table=='audios':
            consult = f"INSERT INTO {table} ({columns}) VALUES ({values})"
        self.cursor.execute(consult)
        self.session.commit()

    def delete(self, table):
        # Preparar la consulta SQL de delete
        consult = f"DELETE FROM {table} *"
        self.cursor.execute(consult)
        self.session.commit()

    def delete_table(self, table_name):
        # Preparar la consulta SQL para borrar la tabla
        consult = f"DROP TABLE IF EXISTS {table_name}"
        self.cursor.execute(consult)
        self.session.commit()

    def create_table(self, table_name, table_structure):
        # Preparar la consulta SQL para crear la tabla
        consult = f"CREATE TABLE IF NOT EXISTS {table_name} ({table_structure})"
        self.cursor.execute(consult)
        self.session.commit()
    
    def close_session(self):
        self.usuario=None
        self.password=None
        self.respuesta=None
        self.cursor.close()
        self.session.close()