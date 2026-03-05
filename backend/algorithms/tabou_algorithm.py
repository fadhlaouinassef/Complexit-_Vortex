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

def run_tabou_evrp(params):
    """Main Tabu Search algorithm function for EVRP."""
    points, demands, total_n_customers, nodes_for_map = load_data('R215_21y_n.txt')
    
    capacity = float(params.get('capacity', 250.0))
    tabu_size = int(params.get('tabu_size', 30))
    nb_neighbors = int(params.get('nb_neighbors', 40))
    max_cycle = int(params.get('max_iterations', 100))
    requested_customers = int(params.get('customers', total_n_customers))
    
    # Filter to use only requested amount of customers
    n_customers = min(total_n_customers, requested_customers)
    points = points[:n_customers + 1]
    demands = demands[:n_customers + 1]
    
    # Update nodes_for_map to only include the customers we are routing
    filtered_nodes = [n for n in nodes_for_map if n['type'] != 'customer' or (n['id'].startswith('C') and int(n['id'][1:]) < n_customers)]
    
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
    def get_neighbors(order):
        neighbors = []
        for _ in range(nb_neighbors):
            neighbor = order.copy()
            # Swap move
            i, j = random.sample(range(n_customers), 2)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
            neighbors.append((neighbor, frozenset({order[i], order[j]})))
        return neighbors

    # Initialization
    current_order = np.random.permutation(n_customers)
    current_cost = evaluate(current_order)
    
    best_order = current_order.copy()
    best_cost = current_cost
    initial_cost = best_cost
    
    history = [{"it": -1, "val": round(float(initial_cost), 2)}]
    tabu_list = []
    
    start_time = time.time()
    
    for cycle in range(max_cycle):
        neighbors = get_neighbors(current_order)
        
        best_cand_order = None
        best_cand_cost = float('inf')
        best_cand_move = None
        
        for neighbor, move in neighbors:
            cost = evaluate(neighbor)
            
            # Aspiration criterion: allow tabu move if it's better than global best
            if move not in tabu_list or cost < best_cost:
                if cost < best_cand_cost:
                    best_cand_cost = cost
                    best_cand_order = neighbor
                    best_cand_move = move
        
        if best_cand_order is not None:
            current_order = best_cand_order
            current_cost = best_cand_cost
            
            # Update tabu list
            tabu_list.append(best_cand_move)
            if len(tabu_list) > tabu_size:
                tabu_list.pop(0)
            
            # Update global best
            if current_cost < best_cost:
                best_cost = current_cost
                best_order = current_order.copy()
        
        history.append({"it": cycle, "val": round(float(best_cost), 2)})
        
        if cycle % 10 == 0 or cycle == max_cycle - 1:
            print(f"Tabu Iteration {cycle}/{max_cycle} - Best Cost: {best_cost:.2f}")

    # Route formatting
    routes = []
    current, load = [0], 0.0
    for idx in best_order:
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
            "algorithm": "Tabou",
            "chartData": [{"it": int(d["it"]), "val": float(d["val"])} for d in history]
        }
    }