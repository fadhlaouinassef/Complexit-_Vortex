import sys
import os

# Add the backend directory to sys.path
backend_path = r'c:\Users\nasse\OneDrive\Bureau\Complexité\backend'
sys.path.append(backend_path)

from abc_algorithm import run_abc_evrp

params = {
    'sn': '40',
    'limit': '60',
    'max_iterations': '100',
    'capacity': '250.0'
}

try:
    print("Starting ABC algorithm test...")
    # Change CWD to backend so it finds the data file
    os.chdir(backend_path)
    result = run_abc_evrp(params)
    print("Success!")
    print(f"Distance: {result['results']['distance']}")
    print(f"Iterations: {result['results']['iterations']}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
