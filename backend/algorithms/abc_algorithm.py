# -*- coding: utf-8 -*-
import numpy as np
import pandas as pd
import random
import time
import os

def load_data(file_path='R215_21y_n.txt'):
    """Reads the data from the text file."""
    if not os.path.exists(file_path):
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

def run_abc_evrp(params):
    """Main ABC algorithm function for EVRP."""
    points, demands, total_n_customers, nodes_for_map = load_data('R215_21y_n.txt')
    
    capacity = float(params.get('capacity', 250.0))
    SN = int(params.get('sn', 40))
    limit = int(params.get('limit', 60))
    max_cycle = int(params.get('max_iterations', 100))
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

    def apply_2opt(perm):
        new_perm = perm.copy()
        if len(new_perm) < 4: return new_perm
        i, j = sorted(random.sample(range(len(new_perm)), 2))
        new_perm[i:j] = new_perm[i:j][::-1]
        return new_perm

    def nearest_neighbor_init():
        unvisited = list(range(n_customers))
        order = []
        curr = 0 # Depot
        while unvisited:
            best_c = unvisited[0]
            best_dist = euclidean_distance(curr, best_c + 1)
            for c in unvisited[1:]:
                d = euclidean_distance(curr, c + 1)
                if d < best_dist:
                    best_dist = d
                    best_c = c
            order.append(best_c)
            unvisited.remove(best_c)
            curr = best_c + 1
        return np.array(order)

    # Initialization
    food = [np.random.permutation(n_customers) for _ in range(SN)]
        
    cost = np.array([evaluate(p) for p in food])
    trial = np.zeros(SN, dtype=int)
    
    best_idx = np.argmin(cost)
    best_cost = cost[best_idx]
    best_perm = food[best_idx].copy()
    initial_cost = best_cost
    
    history = [{"it": -1, "val": round(float(initial_cost), 2)}]
    start_time = time.time()
    
    for cycle in range(max_cycle):
        # Employed bees
        for i in range(SN):
            # Try to improve using 2-opt
            new_perm = apply_2opt(food[i])
            new_c = evaluate(new_perm)
            
            if new_c < cost[i]:
                food[i], cost[i], trial[i] = new_perm, new_c, 0
            else:
                trial[i] += 1
        
        # Onlooker bees
        # Use probability based on fitness
        fitness = 1.0 / (1.0 + cost)
        prob = fitness / fitness.sum()
        for _ in range(SN):
            i = np.random.choice(SN, p=prob)
            new_perm = apply_2opt(food[i])
            new_c = evaluate(new_perm)
            if new_c < cost[i]:
                food[i], cost[i], trial[i] = new_perm, new_c, 0
            else:
                trial[i] += 1
                
        # Scout bees
        for i in range(SN):
            if trial[i] > limit:
                food[i] = np.random.permutation(n_customers)
                cost[i], trial[i] = evaluate(food[i]), 0
                
        # Best global update
        min_idx = np.argmin(cost)
        if cost[min_idx] < best_cost:
            best_cost, best_perm = cost[min_idx], food[min_idx].copy()
            
        history.append({"it": cycle, "val": round(float(best_cost), 2)})
        
        if cycle % 10 == 0 or cycle == max_cycle - 1:
            print(f"ABC Iteration {cycle}/{max_cycle} - Best Cost: {best_cost:.2f}")

    # Route formatting
    routes = []
    current, load = [0], 0.0
    for idx in best_perm:
        node = int(idx) + 1 # Force Python int
        if load + demands[node] > capacity:
            current.append(0)
            routes.append(current)
            current, load = [0, node], float(demands[node])
        else:
            current.append(node)
            load += float(demands[node])
    current.append(0)
    routes.append(current)

    # Convert all lists/values to standard Python types for JSON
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
            "algorithm": "ABC",
            "chartData": [{"it": int(d["it"]), "val": float(d["val"])} for d in history]
        }
    }
