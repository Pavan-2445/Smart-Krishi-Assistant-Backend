import pickle
import numpy as np
import joblib

model = joblib.load(open("app/models/crop_model.pkl", "rb"))
encoder = joblib.load(open("app/models/crop_label_encoder (1).pkl", "rb"))

def predict_crop(data: dict):
    features = np.array([list(data.values())])
    prediction = model.predict(features)
    crop = encoder.inverse_transform(prediction)
    
    return crop[0]