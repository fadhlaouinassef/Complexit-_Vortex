# -*- coding: utf-8 -*-
import numpy as np
import pandas as pd
import random
import time
import os

def load_data(file_path='R215_21y_n.txt'):
    """Reads the data from the text file."""
    if not os.path.exists(file_path):
        # Print current directory to debug
        print(f"Current directory: {os.getcwd()}")
        # Try to find the file in one level up
        if os.path.exists(os.path.join('..', file_path)):
            file_path = os.path.join('..', file_path)
        else:
            raise FileNotFoundError(f"Fichier {file_path} introuvable.")
        
    data = pd.read_csv(file_path, sep=r'\s+', header=0)
    
    # Extraction dépôt (D0)
    depot_row = data[data['StringID'] == 'D0']
    if depot_row.empty:
        raise ValueError("Dépôt D0 introuvable dans le fichier")
    depot = depot_row[['x', 'y']].values[0].astype(float)
    
    # Clients uniquement (type 'c')
    customers = data[data['Type'] == 'c'].reset_index(drop=True)
    customers['x'] = customers['x'].astype(float)
    customers['y'] = customers['y'].astype(float)
    
    # Stations (type 's' or 'f')
    stations = data[data['Type'].isin(['s', 'f'])].reset_index(drop=True)
    stations['x'] = stations['x'].astype(float)
    stations['y'] = stations['y'].astype(float)
    
    # Tableau numpy : index 0 = dépôt, 1..N = clients
    points = np.vstack([depot, customers[['x', 'y']].values])
    demands = np.zeros(len(points))
    demands[1:] = customers['demand'].values
    
    # Visualization data
    nodes_for_map = []
    nodes_for_map.append({"id": "D0", "type": "depot", "x": float(depot[0]), "y": float(depot[1])})
    for _, row in customers.iterrows():
        nodes_for_map.append({"id": str(row['StringID']), "type": "customer", "x": float(row['x']), "y": float(row['y'])})
    for _, row in stations.iterrows():
        nodes_for_map.append({"id": str(row['StringID']), "type": "station", "x": float(row['x']), "y": float(row['y'])})
        
    return points, demands, len(customers), nodes_for_map

def run_genetic_evrp(params):
    """Main Genetic Algorithm function for EVRP."""
    points, demands, total_n_customers, nodes_for_map = load_data('R215_21y_n.txt')
    
    capacity = float(params.get('capacity', 250.0))
    pop_size = int(params.get('pop_size', 50))
    generations = int(params.get('max_iterations', 100))
    mutation_rate = float(params.get('mutation_rate', 0.1))
    elitism = int(params.get('elitism', 2))
    requested_customers = int(params.get('customers', total_n_customers))
    
    # Filter to use only requested amount of customers
    n_customers = min(total_n_customers, requested_customers)
    points = points[:n_customers + 1]
    demands = demands[:n_customers + 1]
    
    # Update nodes_for_map to only include the customers we are routing
    filtered_nodes = [n for n in nodes_for_map if n['type'] != 'customer' or int(n['id'][1:]) < n_customers]
    
    def euclidean_distance(i, j):
        return np.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1])

    def evaluate(perm):
        total_cost = 0.0
        i = 0
        while i < n_customers:
            load = 0.0
            last = 0 
            route_cost = 0.0
            start_i = i
            while (i < n_customers and load + demands[perm[i] + 1] <= capacity):
                node = perm[i] + 1
                route_cost += euclidean_distance(last, node)
                load += demands[node]
                last = node
                i += 1
            route_cost += euclidean_distance(last, 0)
            total_cost += route_cost
            if i == start_i: return 1e9
        return total_cost

    # Operators
    def crossover(parent1, parent2):
        size = len(parent1)
        start, end = sorted(random.sample(range(size), 2))
        child = [-1] * size
        child[start:end+1] = parent1[start:end+1]
        
        pointer = 0
        for gene in parent2:
            if gene not in child:
                while child[pointer] != -1:
                    pointer += 1
                child[pointer] = gene
        return np.array(child)

    def mutate(individual):
        if random.random() < mutation_rate:
            i, j = random.sample(range(len(individual)), 2)
            individual[i], individual[j] = individual[j], individual[i]
        return individual

    def tournament_selection(population, fitnesses, k=3):
        selected_indices = random.sample(range(len(population)), k)
        best_idx = selected_indices[0]
        for idx in selected_indices[1:]:
            if fitnesses[idx] < fitnesses[best_idx]:
                best_idx = idx
        return population[best_idx]

    # Initialization
    population = [np.random.permutation(n_customers) for _ in range(pop_size)]
    fitnesses = np.array([evaluate(p) for p in population])
    
    best_idx = np.argmin(fitnesses)
    best_cost = fitnesses[best_idx]
    best_perm = population[best_idx].copy()
    initial_cost = best_cost
    
    history = [{"it": -1, "val": round(float(initial_cost), 2)}]
    start_time = time.time()
    
    for gen in range(generations):
        # Elitism
        sorted_indices = np.argsort(fitnesses)
        new_population = [population[i].copy() for i in sorted_indices[:elitism]]
        
        while len(new_population) < pop_size:
            p1 = tournament_selection(population, fitnesses)
            p2 = tournament_selection(population, fitnesses)
            child = crossover(p1, p2)
            child = mutate(child)
            new_population.append(child)
            
        population = new_population
        fitnesses = np.array([evaluate(p) for p in population])
        
        current_best_idx = np.argmin(fitnesses)
        if fitnesses[current_best_idx] < best_cost:
            best_cost = fitnesses[current_best_idx]
            best_perm = population[current_best_idx].copy()
            
        history.append({"it": gen, "val": round(float(best_cost), 2)})
        
        if gen % 10 == 0 or gen == generations - 1:
            print(f"GA Generation {gen}/{generations} - Best Cost: {best_cost:.2f}")

    # Route formatting
    routes = []
    current, load = [0], 0.0
    for idx in best_perm:
        node = int(idx) + 1 
        if load + demands[node] > capacity:
            current.append(0)
            routes.append(current)
            current, load = [0, node], float(demands[node])
        else:
            current.append(node)
            load += float(demands[node])
    current.append(0)
    routes.append(current)

    formatted_routes = [[int(n) for n in r] for r in routes]

    return {
        "status": "success",
        "results": {
            "distance": round(float(best_cost), 2),
            "initialDistance": round(float(initial_cost), 2),
            "time": round(time.time() - start_time, 3),
            "route": formatted_routes[0],
            "all_routes": formatted_routes,
            "nodes": filtered_nodes,
            "fitness": round(float(1 / (best_cost + 0.001)), 6),
            "iterations": int(generations),
            "maxIterations": int(generations),
            "algorithm": "Génétique",
            "chartData": [{"it": int(d["it"]), "val": float(d["val"])} for d in history]
        }
    }
