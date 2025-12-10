from os import path
from pickle import load, dump
from keras.models import load_model
from keras.callbacks import EarlyStopping
from numpy import array, concatenate, loadtxt, savetxt, max, argmax
from pandas import DataFrame, read_excel
from sklearn import preprocessing
from sklearn.calibration import LabelEncoder
from sklearn.model_selection import train_test_split
from Functions.Audio_Features_Extract import extract_features
from Functions import Manage_Files, Variables
from keras import utils, models, layers

def train_model(progress):
    df= read_excel("tabla_datos.xlsx")
    labels = df.Persona
    y = array(labels)
    resp_number=len(labels)

    if path.exists('label_encoder.pkl'):
        with open('label_encoder.pkl', 'rb') as f:
            lb = load(f)
        y = utils.to_categorical(lb.fit_transform(y),resp_number)
    else:
        lb=LabelEncoder()
        y = utils.to_categorical(lb.fit_transform(y),resp_number)
    with open('label_encoder.pkl', 'wb') as f:
        dump(lb, f)
    #classes=lb.classes_
    #print(classes)

    # Asigna a df solamente los datos nuevos
    new_df=read_excel("Ultimos_datos.xlsx")
    ##--tenemos que simular el mismo pre procesamiento para este audio.
    features_label = new_df.apply(extract_features, axis=1)

    new_features=[]
    #De la lista generada construimos un array de datos, el cual ingresará a nuestra red neronal

    for i in range(0, len(features_label)):

        new_features.append(concatenate((features_label[i][0], features_label[i][1], 
                    features_label[i][2], features_label[i][3],
                    features_label[i][4]), axis=0))
        
    progress.emit(30)

    if path.exists('log.txt'):
        features = loadtxt("log.txt")
        new_features = array(new_features)
        features = concatenate((features, new_features))
    else:
        features = new_features

    savetxt("log.txt", features)

    # Cargar el modelo previamente entrenado
    X_new_train = array(features)


    if path.exists('modelo.keras'):
        model = load_model('modelo.keras')
        model.pop()
        model.add(layers.Dense(resp_number, activation='softmax', name=f'dense_output_{resp_number}'))
        model.compile(loss='categorical_crossentropy', metrics=['accuracy'], optimizer='adam')
    else:
        model = models.Sequential()
        model.add(layers.Dense(193, input_shape=(193,), activation = 'relu'))
        model.add(layers.Dropout(0.1))
        model.add(layers.Dense(128, activation = 'relu'))
        model.add(layers.Dropout(0.25))  
        model.add(layers.Dense(128, activation = 'relu'))
        model.add(layers.Dropout(0.5))    
        model.add(layers.Dense(resp_number, activation = 'softmax'))##<-- numero de categorias a predecir
        model.compile(loss='categorical_crossentropy', metrics=['accuracy'], optimizer='adam')

    progress.emit(40)
    # Dividir los datos por persona
    grouped = df.groupby('Persona')
    X_train = []
    y_train = []
    X_val = []
    y_val = []
    for name, group in grouped:
        # Verificar que cada persona tenga al menos un audio en el conjunto de validación
        if len(group)==1:
            X_train.extend(X_new_train[group.index])
            y_train.extend(y[group.index])
            X_val.extend(X_new_train[group.index])
            y_val.extend(y[group.index])
        else:
            # Seleccionar un 80% para entrenamiento y el resto para validación
            train_index, val_index = train_test_split(group.index, test_size=0.2, stratify=group['Persona'])
            X_train.extend(X_new_train[train_index])
            y_train.extend(y[train_index])
            X_val.extend(X_new_train[val_index])
            y_val.extend(y[val_index])

    progress.emit(50)

    # Convertir listas a arrays de numpy
    X_train = array(X_train)
    X_train = preprocessing.normalize(X_train,norm='l2')
    y_train = array(y_train)
    X_val = array(X_val)
    X_val = preprocessing.normalize(X_val,norm='l2')
    y_val = array(y_val)

    early_stop = EarlyStopping(monitor='val_loss', min_delta=0, patience=100, verbose=1, mode='auto')
    history = model.fit(X_train, y_train, batch_size=256, epochs=150, validation_data=(X_val, y_val), callbacks=[early_stop])
    
    #progress.emit(80)
    # Guardar el modelo actualizado
    model.save('modelo.keras')

    # Guardar el archivo con las caracteristicas de los audios, el modelo actualizado y un archivo con la tabala de datos del usuario en el servidor.
    Manage_Files.upload_file("log.txt", "", "Files")
    Manage_Files.upload_file("modelo.keras", "", "Files")
    Manage_Files.upload_file("tabla_datos.xlsx", "", "Files")
    Manage_Files.upload_file("label_encoder.pkl", "", "Files")
    progress.emit(90)


def prediction(audio, real_time):
    df=read_excel("tabla_datos.xlsx")
    labels = df.Persona
    y = array(labels)
    with open('label_encoder.pkl', 'rb') as f:
        lb = load(f)
    y = utils.to_categorical(lb.fit_transform(y),100)
    model = models.load_model('modelo.keras')
    # Carga los datos desde el archivo de texto
    saved_features = loadtxt("log.txt")
    features = saved_features

    ##--separamos los valores X y los valores Y
    array(features)
    y = array(labels)
    ##--tenemos que simular el mismo pre procesamiento para este audio.
    data= DataFrame(columns=('ID', 'Persona'))

    #data.loc[len(data)]=[audio,'Audios_Nuevos'] 
    if real_time:
        data.loc[len(data)]=[audio,'Audios_Nuevos']
    else:
        data.loc[len(data)]=[audio,'Audio_segments']
    nuevo = data.apply(extract_features, axis=1)

    features_new = []

    for i in range(0, len(nuevo)):

        features_new.append(concatenate((nuevo[i][0], nuevo[i][1], 

                    nuevo[i][2], nuevo[i][3],

                    nuevo[i][4]), axis=0))
        print(features_new)

    ##--separamos los valores X y los valores Y

    Xnuevo = array(features_new)
    Xnuevo =preprocessing.normalize(Xnuevo,norm='l2')

        # Realiza la predicción
    class_indices = model.predict(Xnuevo)
    
    confidence = max(class_indices, axis=1)
    print(class_indices)
    print(confidence)
    with open('label_encoder.pkl', 'rb') as f:
        lb = load(f)
    classes=lb.classes_
    print(classes)
    # Establece un umbral de confianza
    confidence_threshold = 0.2 # Ajusta este valor según sea necesario
    
    # Determina si la confianza es suficiente para una predicción
    if confidence < confidence_threshold:
        # Si la confianza es menor que el umbral, clasifica como "persona desconocida"
        preds = array(['Persona desconocida'])
    else:
        # Si la confianza es mayor o igual al umbral, utiliza la predicción original
        preds = lb.inverse_transform(argmax(class_indices, axis=1))
    
    return preds[0]