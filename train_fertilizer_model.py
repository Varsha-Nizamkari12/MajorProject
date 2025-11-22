# train_fertilizer_model.py
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import pickle

# Example dataset
data = {
    "crop": ["Wheat", "Wheat", "Rice", "Maize", "Tomato", "Potato", "Onion"],
    "soil": ["Black", "Red", "Sandy", "Loamy", "Loamy", "Sandy", "Black"],
    "fertilizer": [
        "NPK 20:10:10",
        "NPK 10:20:10",
        "NPK 15:15:15",
        "NPK 10:10:20",
        "NPK 12:12:17",
        "NPK 15:15:15",
        "NPK 10:20:10"
    ]
}

df = pd.DataFrame(data)

# Encode categorical features
crop_enc = LabelEncoder()
soil_enc = LabelEncoder()
fert_enc = LabelEncoder()

df['crop_enc'] = crop_enc.fit_transform(df['crop'])
df['soil_enc'] = soil_enc.fit_transform(df['soil'])
df['fert_enc'] = fert_enc.fit_transform(df['fertilizer'])

X = df[['crop_enc', 'soil_enc']]
y = df['fert_enc']

# Train model
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y)

# Save model and encoders
with open("fertilizer_model.pkl", "wb") as f:
    pickle.dump({
        "model": model,
        "crop_enc": crop_enc,
        "soil_enc": soil_enc,
        "fert_enc": fert_enc
    }, f)

print("Model saved as fertilizer_model.pkl")


