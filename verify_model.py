import pandas as pd
from predict import predict_engine_condition
import os

def verify():
    test_file = 'EngineData.csv'
    print(f"Loading test data from '{test_file}'...")
    
    if not os.path.exists(test_file):
        print(f"Error: {test_file} not found.")
        return

    try:
        # File has no header, so providing names manually
        column_names = ['Engine rpm', 'Lub oil pressure', 'Fuel pressure', 'Coolant pressure', 'lub oil temp', 'Coolant temp', 'Engine Condition']
        df = pd.read_csv(test_file, names=column_names)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    total_records = len(df)
    correct_predictions = 0

    print(f"Verifying {total_records} records...")

    # Iterate over each row
    for index, row in df.iterrows():
        # true_condition = int(row['Engine Condition'])
        true_condition = int(row.iloc[-1]) # Assuming last column is target, safe if name varies
        
        # Predict
        pred = predict_engine_condition(
            row['Engine rpm'], 
            row['Lub oil pressure'], 
            row['Fuel pressure'], 
            row['Coolant pressure'], 
            row['lub oil temp'], 
            row['Coolant temp']
        )
        
        if pred == true_condition:
            correct_predictions += 1
            
    accuracy = (correct_predictions / total_records) * 100
    
    print("\nVerification Results:")
    print(f"Total Records: {total_records}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Accuracy: {accuracy:.2f}%")

if __name__ == "__main__":
    verify()
