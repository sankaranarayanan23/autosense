import joblib
import pandas as pd
import os

# Global model cache to avoid reloading on every call if imported
_MODEL = None

def get_model():
    global _MODEL
    if _MODEL is None:
        model_path = 'engine_model.pkl'
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file '{model_path}' not found. Please run train_model.py first.")
        try:
            _MODEL = joblib.load(model_path)
        except Exception as e:
            print(f"Error loading model: {e}")
            return None
    return _MODEL

def predict_engine_condition(rpm, lub_oil_pressure, fuel_pressure, coolant_pressure, lub_oil_temp, coolant_temp):
    """
    Predicts engine condition based on input parameters.
    Returns: 1 (Good) or 0 (Bad)
    """
    model = get_model()
    if model is None:
        return None

    # Create a DataFrame for the single input
    params = {
        'Engine rpm': rpm,
        'Lub oil pressure': lub_oil_pressure,
        'Fuel pressure': fuel_pressure,
        'Coolant pressure': coolant_pressure,
        'lub oil temp': lub_oil_temp,
        'Coolant temp': coolant_temp
    }
    
    # Ensure column order matches training
    input_df = pd.DataFrame([params], columns=['Engine rpm', 'Lub oil pressure', 'Fuel pressure', 'Coolant pressure', 'lub oil temp', 'Coolant temp'])
    
    try:
        prediction = model.predict(input_df)[0]
        return int(prediction)
    except Exception as e:
        print(f"Prediction Error: {e}")
        return None

if __name__ == "__main__":
    print("Interactive Mode:")
    try:
        r = float(input("Engine rpm: "))
        l = float(input("Lub oil pressure: "))
        f = float(input("Fuel pressure: "))
        c = float(input("Coolant pressure: "))
        lt = float(input("lub oil temp: "))
        ct = float(input("Coolant temp: "))
        
        result = predict_engine_condition(r, l, f, c, lt, ct)
        print(f"Prediction: {result} ({'GOOD' if result == 1 else 'BAD'})")
    except ValueError:
        print("Invalid input.")
