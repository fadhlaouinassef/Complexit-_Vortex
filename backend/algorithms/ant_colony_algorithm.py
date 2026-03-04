# -*- coding: utf-8 -*-
import numpy as np
import pandas as pd
import random
import time
import os

def load_data(file_path='R215_21y_n.txt'):
    """Reads the data from the text file."""
    if not os.path.exists(file_path):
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

def run_ant_colony_evrp(params):
    """Main Ant Colony Optimization algorithm function for EVRP."""
    points, demands, total_n_customers, nodes_for_map = load_data('R215_21y_n.txt')
    
    capacity = float(params.get('capacity', 250.0))
    n_ants = int(params.get('n_ants', 20))
    max_cycle = int(params.get('max_iterations', 100))
    alpha = float(params.get('alpha', 1.0))
    beta = float(params.get('beta', 2.0))
    rho = float(params.get('rho', 0.5))
    Q = float(params.get('q', 100.0))
    requested_customers = int(params.get('customers', total_n_customers))
    
    # Filter to use only requested amount of customers
    n_customers = min(total_n_customers, requested_customers)
    points = points[:n_customers + 1]
    demands = demands[:n_customers + 1]
    
    # Update nodes_for_map to only include the customers we are routing
    filtered_nodes = [n for n in nodes_for_map if n['type'] != 'customer' or int(n['id'][1:]) < n_customers]
    
    def euclidean_distance(i, j):
        return np.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1])

    # Precalculate distance matrix for faster access
    dist_matrix = np.zeros((n_customers + 1, n_customers + 1))
    for i in range(n_customers + 1):
        for j in range(n_customers + 1):
            dist_matrix[i][j] = euclidean_distance(i, j)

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
                route_cost += dist_matrix[last][node]
                load += demands[node]
                last = node
                i += 1
            route_cost += dist_matrix[last][0]
            total_cost += route_cost
            if i == start_i: return 1e9
        return total_cost

    # ACO Specific Initialization
    pheromone = np.ones((n_customers, n_customers))
    
    best_cost = float('inf')
    best_perm = None
    initial_cost = 0
    
    history = []
    start_time = time.time()
    
    for cycle in range(max_cycle):
        all_perms = []
        all_costs = []
        
        for ant in range(n_ants):
            # Each ant builds a permutation of customers (0 to n_customers-1)
            unvisited = list(range(n_customers))
            current_perm = []
            
            # Start at a random customer
            curr = random.choice(unvisited)
            current_perm.append(curr)
            unvisited.remove(curr)
            
            while unvisited:
                prev = current_perm[-1]
                probs = []
                for node in unvisited:
                    # distance in points matrix is node+1 (0 is depot)
                    dist = dist_matrix[prev + 1][node + 1]
                    if dist == 0: dist = 0.0001
                    
                    tau = pheromone[prev][node] ** alpha
                    eta = (1.0 / dist) ** beta
                    probs.append(tau * eta)
                
                probs = np.array(probs)
                if probs.sum() == 0:
                    next_node = random.choice(unvisited)
                else:
                    probs = probs / probs.sum()
                    next_node = np.random.choice(unvisited, p=probs)
                
                current_perm.append(next_node)
                unvisited.remove(next_node)
            
            current_perm = np.array(current_perm)
            cost = evaluate(current_perm)
            
            all_perms.append(current_perm)
            all_costs.append(cost)
            
            if cost < best_cost:
                best_cost = cost
                best_perm = current_perm.copy()
                if cycle == 0 and ant == 0:
                    initial_cost = best_cost

        # Pheromone Update
        pheromone *= (1.0 - rho)
        for perm, cost in zip(all_perms, all_costs):
            deposit = Q / (cost + 0.001)
            for i in range(len(perm) - 1):
                pheromone[perm[i]][perm[i+1]] += deposit
                pheromone[perm[i+1]][perm[i]] += deposit
        
        if cycle == 0:
            initial_cost = best_cost
            history.append({"it": -1, "val": round(float(initial_cost), 2)})

        history.append({"it": cycle, "val": round(float(best_cost), 2)})
        
        if cycle % 10 == 0 or cycle == max_cycle - 1:
            print(f"ACO Iteration {cycle}/{max_cycle} - Best Cost: {best_cost:.2f}")

    # Route formatting (same logic as ABC/GA)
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
            "iterations": int(max_cycle),
            "maxIterations": int(max_cycle),
            "algorithm": "Ant Colony",
            "chartData": [{"it": int(d["it"]), "val": float(d["val"])} for d in history]
        }
    }
