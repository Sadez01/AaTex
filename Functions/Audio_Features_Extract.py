from librosa import feature, effects, stft, load
from numpy import mean, abs
from Functions import Variables


def extract_features(file):
    # Carga el archivo de audio como una serie de tiempo de coma flotante y asigna la frecuencia de muestreo predeterminada
    # La serie de tiempo está almacenada en [X]
    if file.Persona=="Audios_Nuevos" or file.Persona=="Audio_segments":
        X, sample_rate = load(f"Audios/{file.Persona}/{file.ID}", res_type='kaiser_fast') 
    else:
        X, sample_rate = load(f"Audios/{Variables.db.usuario}/{file.Persona}/{file.ID}", res_type='kaiser_fast') 
    
    # Genera Mel-frequency cepstral coefficients (MFCCs) de la serie de tiempo
    mfccs = mean(feature.mfcc(y=X, sr=sample_rate, n_mfcc=40).T, axis=0)
    # Genera una transformada de Fourier a corto plazo (STFT) para usar en chroma_stft
    stf = abs(stft(X))

    # Calcula un cromagrama a partir de una forma de onda o espectrograma de potencia.
    chroma = mean(feature.chroma_stft(S=stf, sr=sample_rate).T, axis=0)

    # Calcula un espectograma de mel-scaled 
    mel = mean(feature.melspectrogram(y=X, sr=sample_rate).T, axis=0)

    # Calcula el contraste espectral
    contrast = mean(feature.spectral_contrast(S=stf, sr=sample_rate).T, axis=0)

    # Calcula las características del centroide tonal (tonnetz)
    tonnetz = mean(feature.tonnetz(y=effects.harmonic(X), sr=sample_rate).T, axis=0)
    

    return mfccs, chroma, mel, contrast, tonnetz, file.Persona
