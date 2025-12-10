import pytest
from PosgreDB import Data_Base

@pytest.mark.parametrize(
        "user, password",
        [
            ("august", "Au.1"),
            ("ramon", "Ra.1")
        ]
)
def test_create_user(user, password):
    db=Data_Base()
    db.create_user(user,password)

    print(db.usuario)

    assert db.usuario == user , "No se ha creado el usuario correctamente"
    db.close_session()

@pytest.mark.parametrize(
        "table, columns, value",
        [
            ("personas", "nombre", "Frida"),
            ("personas", "nombre", "Amanda")
        ]
)
def test_insertar_personas(table, columns, value):
    values=f"'{value}'"
    db=Data_Base()
    db.iniciar_Sesion("august", "Au.1")
    db.insert(table, columns, values)
    db.select('*', f"personas WHERE nombre='{value}'")
    print(db.respuesta)
    assert db.respuesta != [], "No se inserto con exito el audio"
    db.close_session()

@pytest.mark.parametrize(
        "table, columns, value1, value2",
        [
            ("audios", "audio_name, persona_name", "grabacion10.wav", "Frida"),
            ("audios", "audio_name, persona_name", "grabacion11.wav", "Amanda")
        ]
)
def test_insertar_audios(table, columns, value1, value2):
    values=f"'{value1}', '{value2}'"
    db=Data_Base()
    db.iniciar_Sesion("august", "Au.1")
    db.insert(table, columns, values)
    db.select('*', f"audios WHERE persona_name='{value2}'")
    print(db.respuesta)
    assert value1 in db.respuesta[0], "No se inserto con exito el audio"
    db.close_session()