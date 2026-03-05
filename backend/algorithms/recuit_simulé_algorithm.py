# -*- coding: utf-8 -*-
import numpy as np
import pandas as pd
import random
import time
import os
import math

def load_data(file_path='R215_21y_n.txt'):
    """Unified data loader for the project."""
    if not os.path.exists(file_path):
        if os.path.exists(os.path.join('..', file_path)):
            file_path = os.path.join('..', file_path)
        else:
            raise FileNotFoundError(f"Fichier {file_path} introuvable.")
        
    data = pd.read_csv(file_path, sep=r'\s+', header=0)
    
    # Depot (D0)
    depot_row = data[data['StringID'] == 'D0']
    depot = depot_row[['x', 'y']].values[0].astype(float)
    
    # Customers (type 'c')
    customers_df = data[data['Type'] == 'c'].reset_index(drop=True)
    
    # Stations (type 's' or 'f')
    stations_df = data[data['Type'].isin(['s', 'f'])].reset_index(drop=True)
    
    # Unified points array: [Depot, Customers, Stations]
    points = np.vstack([
        depot, 
        customers_df[['x', 'y']].values,
        stations_df[['x', 'y']].values
    ]).astype(float)
    
    demands = np.zeros(len(points))
    demands[1:len(customers_df)+1] = customers_df['demand'].values
    
    # Shared info
    n_cust = len(customers_df)
    n_stat = len(stations_df)
    
    # Visualization nodes
    nodes_for_map = []
    nodes_for_map.append({"id": "D0", "type": "depot", "x": float(depot[0]), "y": float(depot[1])})
    for i, row in customers_df.iterrows():
        nodes_for_map.append({"id": f"C{i}", "type": "customer", "x": float(row['x']), "y": float(row['y'])})
    for i, row in stations_df.iterrows():
        nodes_for_map.append({"id": f"S{i}", "type": "station", "x": float(row['x']), "y": float(row['y'])})
        
    return points, demands, n_cust, n_stat, nodes_for_map

def run_recuit_simule_evrp(params):
    """Integrated version of your Simulated Annealing logic."""
    points, demands, total_n_cust, n_stat, nodes_for_map = load_data('R215_21y_n.txt')
    
    # Parameters from UI or defaults
    requested_customers = int(params.get('customers', 25))
    n_cust = min(total_n_cust, requested_customers)
    
    # Specific EV parameters from your logic
    CAPACITE_BATTERIE = float(params.get('battery', 200.0))
    CONSOMMATION_PAR_KM = 1.0 # fixed at 1.0 as per your script
    
    # SA parameters
    T_MAX = float(params.get('t_max', 100.0))
    T_MIN = float(params.get('t_min', 0.1))
    ALPHA = float(params.get('alpha', 0.99))
    INTERNAL_ITERS = 100 # Adjusted from your 5000 to be responsive on web
    
    # Indices
    INDEX_DEPOT = 0
    CUST_INDICES = list(range(1, n_cust + 1))
    STAT_INDICES = list(range(n_cust + 1, n_cust + 1 + n_stat))

    # Precalculate distance matrix
    dist_matrix = np.sqrt(((points[:, np.newaxis, :] - points[np.newaxis, :, :]) ** 2).sum(axis=2))

    def trouver_station_proche(curr):
        best_s, best_d = STAT_INDICES[0], dist_matrix[curr][STAT_INDICES[0]]
        for s in STAT_INDICES[1:]:
            d = dist_matrix[curr][s]
            if d < best_d:
                best_d, best_s = d, s
        return best_s

    def calculer_cout_et_batterie(tournee):
        cout = 0
        batt = CAPACITE_BATTERIE
        pos = INDEX_DEPOT
        for client in tournee:
            d = dist_matrix[pos][client]
            if batt - (d * CONSOMMATION_PAR_KM) < 0:
                s = trouver_station_proche(pos)
                cout += dist_matrix[pos][s]
                batt = CAPACITE_BATTERIE
                pos = s
                d = dist_matrix[pos][client]
            cout += d
            batt -= d * CONSOMMATION_PAR_KM
            pos = client
        # Return to depot
        d_ret = dist_matrix[pos][INDEX_DEPOT]
        if batt - (d_ret * CONSOMMATION_PAR_KM) < 0:
            s = trouver_station_proche(pos)
            cout += dist_matrix[pos][s] + dist_matrix[s][INDEX_DEPOT]
        else:
            cout += d_ret
        return cout

    def construire_route_complete(tournee):
        route = [INDEX_DEPOT]
        batt = CAPACITE_BATTERIE
        pos = INDEX_DEPOT
        for client in tournee:
            d = dist_matrix[pos][client]
            if batt - (d * CONSOMMATION_PAR_KM) < 0:
                s = trouver_station_proche(pos)
                route.append(int(s)) # index in points
                batt = CAPACITE_BATTERIE
                pos = s
                d = dist_matrix[pos][client]
            route.append(int(client))
            batt -= d * CONSOMMATION_PAR_KM
            pos = client
        # Back to depot
        d_ret = dist_matrix[pos][INDEX_DEPOT]
        if batt - (d_ret * CONSOMMATION_PAR_KM) < 0:
            s = trouver_station_proche(pos)
            route.append(int(s))
        route.append(INDEX_DEPOT)
        return route

    # Optimization
    current_order = list(CUST_INDICES)
    random.shuffle(current_order)
    current_cost = calculer_cout_et_batterie(current_order)
    
    best_order = list(current_order)
    best_cost = current_cost
    initial_cost = best_cost
    
    history = [{"it": -1, "val": round(float(initial_cost), 2)}]
    # SA settings
    MAX_ITERS = int(params.get('max_iterations', 1000))
    T = T_MAX
    
    # Auto-calculate ALPHA to reach T_MIN precisely at the last iteration
    # This ensures the cooling lasts exactly as long as the requested iterations
    if ALPHA == 0.99 or ALPHA == 0.999: # Only auto-adjust if it's the default
        ALPHA = (T_MIN / T_MAX) ** (1.0 / MAX_ITERS)

    start_time = time.time()
    
    for cycle in range(MAX_ITERS):
        if cycle % 100 == 0 or cycle == MAX_ITERS - 1:
            print(f"SA Iteration {cycle}/{MAX_ITERS} - T: {T:.4f} - Best Cost: {best_cost:.2f}")
            
        for _ in range(INTERNAL_ITERS):
            # Neighbor: Swap
            v = list(current_order)
            i, j = random.sample(range(len(v)), 2)
            v[i], v[j] = v[j], v[i]
            
            c_v = calculer_cout_et_batterie(v)
            delta = c_v - current_cost
            
            if delta < 0 or (T > 0 and random.random() < math.exp(-delta / T)):
                current_order = v
                current_cost = c_v
                if current_cost < best_cost:
                    best_cost = current_cost
                    best_order = list(current_order)
        
        # Only log to history every 10 cycles to keep JSON size reasonable
        if cycle % 10 == 0 or cycle == MAX_ITERS - 1:
            history.append({"it": cycle, "val": round(float(best_cost), 2)})
            
        # Refroidissement
        if T > T_MIN:
            T *= ALPHA
        else:
            T = T_MIN

    final_route_indices = construire_route_complete(best_order)
    
    # Format route for frontend mapping
    # Mapping indices back to map IDs
    def map_idx_to_id(idx):
        if idx == 0: return "D0"
        if idx <= n_cust: return f"C{idx-1}"
        return f"S{idx - n_cust - 1}"

    formatted_route_ids = [map_idx_to_id(ix) for ix in final_route_indices]
    
    # We also need a version with 0 for depot and integers for customers for the logic of the map lines
    # The map draws lines using ni, where ni=0 is D0 and ni>0 is C{ni-1}.
    # To support stations, we'll return the raw coordinates or names.
    # Actually, let's keep it simple: the path generator in App.jsx needs to be smart.
    
    # I will return a results structure that App.jsx can use
    return {
        "status": "success",
        "results": {
            "distance": round(float(best_cost), 2),
            "initialDistance": round(float(initial_cost), 2),
            "time": round(time.time() - start_time, 3),
            "route": formatted_route_ids, # String IDs like ["D0", "C1", "S0", "C2", "D0"]
            "all_routes": [formatted_route_ids],
            "nodes": nodes_for_map,
            "fitness": round(float(1 / (best_cost + 0.001)), 6),
            "iterations": int(cycle * INTERNAL_ITERS),
            "maxIterations": 1000 * INTERNAL_ITERS,
            "algorithm": "Recuit Simulé",
            "chartData": [{"it": int(d["it"]), "val": float(d["val"])} for d in history]
        }
    }