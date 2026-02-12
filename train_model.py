import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

def train():
    print("Loading data from 'training.csv'...")
    try:
        data = pd.read_csv('training.csv')
    except FileNotFoundError:
        print("Error: training.csv not found.")
        return

    # Features and Target
    feature_cols = ['Engine rpm', 'Lub oil pressure', 'Fuel pressure', 'Coolant pressure', 'lub oil temp', 'Coolant temp']
    
    # Verify columns exist
    if not all(col in data.columns for col in feature_cols + ['Engine Condition']):
        print(f"Error: Dataset is missing required columns.")
        return

    X = data[feature_cols]
    y = data['Engine Condition']

    print(f"Training Random Forest Classifier on full dataset ({len(data)} records)...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    # Train on 100% of data
    model.fit(X, y)

    print("Saving model to 'engine_model.pkl'...")
    joblib.dump(model, 'engine_model.pkl')
    print("Done.")

if __name__ == "__main__":
    train()
