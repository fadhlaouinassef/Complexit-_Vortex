from flask import Flask, jsonify, request
from flask_cors import CORS
import numpy as np
import time
import random
from algorithms.abc_algorithm import run_abc_evrp
from algorithms.genetic_algorithm import run_genetic_evrp
from algorithms.ant_colony_algorithm import run_ant_colony_evrp
from algorithms.recuit_simulé_algorithm import run_recuit_simule_evrp
from algorithms.tabou_algorithm import run_tabou_evrp

app = Flask(__name__)
CORS(app)

# Solver logic for EVRP
def solve_evrp(params):
    algorithm = params.get('algorithm', 'abc')
    print(f"Solving EVRP with {algorithm}...")
    
    if algorithm.lower() == 'abc':
        return run_abc_evrp(params)
    elif algorithm.lower() == 'genetique':
        return run_genetic_evrp(params)
    elif algorithm.lower() == 'ant_colony' or algorithm.lower() == 'aco':
        return run_ant_colony_evrp(params)
    elif algorithm.lower() == 'recuit' or algorithm.lower() == 'sa':
        return run_recuit_simule_evrp(params)
    elif algorithm.lower() == 'tabou':
        return run_tabou_evrp(params)
    
    return {
        "status": "error",
        "message": f"Algorithm {algorithm} not implemented"
    }

@app.route('/api/solve', methods=['POST'])
def solve():
    data = request.json
    print(f"Solving EVRP with {data['algorithm']}...")
    result = solve_evrp(data)
    return jsonify(result)

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({"status": "running", "engine": "Flask/Python 3.11"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
