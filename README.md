# 🚗⚡ EVRP Optimizer - Electric Vehicle Routing Problem Solver

Ce projet est une interface moderne et professionnelle pour la résolution du problème de tournée de véhicules électriques (EVRP) en utilisant des algorithmes métaheuristiques comme l'**Artificial Bee Colony (ABC)**, le **PSO** et les **Algorithmes Génétiques**.

---

## 🛠️ Installation et Lancement

Suivez les étapes ci-dessous pour lancer l'application localement.

### 1. 🖥️ Backend (Python / Flask)

Le backend gère les calculs d'optimisation et expose une API REST sur le port `5000`.

1.  Ouvrez un terminal et allez dans le dossier `backend` :
    ```bash
    cd backend
    ```
2.  **Méthode Automatique (Windows) :**
    Lancez simplement le fichier batch que j'ai créé. Il s'occupera de créer l'environnement virtuel, d'installer les dépendances et de lancer le serveur :
    ```powershell
    .\setup_and_run.bat
    ```
3.  **Lancement (Windows) :**
    Lancez le serveur avec la commande suivante :
    ```powershell
    .\venv\Scripts\python app.py
    ```

Le serveur sera accessible sur `http://localhost:5000`.

---

### 2. 🎨 Frontend (React / Tailwind CSS)

Le frontend est une application moderne construite avec Vite.

1.  Ouvrez un nouveau terminal et allez dans le dossier `frontend` :
    ```bash
    cd frontend
    ```
2.  Installez les dépendances Node.js :
    ```bash
    npm install
    ```
3.  Lancez le serveur de développement :
    ```bash
    npm run dev
    ```
4.  Ouvrez votre navigateur à l'adresse indiquée (généralement `http://localhost:5173`).

---

## 🚀 Utilisation

1.  Configurez les paramètres (Nombre de véhicules, Capacité batterie, etc.) dans la carte de gauche.
2.  Choisissez l'algorithme souhaité dans le menu déroulant.
3.  Cliquez sur **"Start Optimization"**.
4.  Visualisez les résultats en temps réel :
    *   **Distance totale** et temps d'exécution.
    *   **Meilleure route** optimisée.
    *   **Graphe de convergence** (Performance vs Itérations).
    *   **Carte interactive** (SVG) montrant le dépôt et les clients.

---

## 📚 Stack Technique

*   **Frontend :** React 19, Tailwind CSS v4, Lucide Icons, Framer Motion, Recharts.
*   **Backend :** Python 3.11, Flask, Flask-CORS, NumPy.
*   **Algorithmes :** Artificial Bee Colony (ABC), PSO, GA.

---
*Projet développé pour la recherche et l'optimisation des transports durables.*
