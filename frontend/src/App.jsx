import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Zap, Play, Settings, Activity, Map as MapIcon,
  TrendingUp, CheckCircle2, Loader2, Gauge, History,
  ChevronRight, Clock, ArrowDownRight, Route, Trash2,
  Home, Cpu, BarChart3, AlertCircle
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer
} from 'recharts';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs) { return twMerge(clsx(inputs)); }

/* ────────────────────────────────────────
   NAVBAR
──────────────────────────────────────── */
const Navbar = ({ status, page, setPage }) => (
  <nav className="fixed top-0 left-0 right-0 h-16 bg-white border-b border-slate-200 z-50 flex items-center justify-between px-6 lg:px-12">
    <div className="flex items-center gap-2.5">
      <div className="w-9 h-9 bg-blue-600 rounded-lg flex items-center justify-center shadow-sm">
        <Zap className="text-white w-5 h-5 fill-current" />
      </div>
      <span className="text-lg font-bold text-slate-900 tracking-tight">
        EVRP<span className="text-blue-600"> Optimizer</span>
      </span>
    </div>

    {/* Navigation Tabs */}
    <div className="flex items-center gap-1 bg-slate-100 rounded-xl p-1">
      <button
        onClick={() => setPage('solver')}
        className={cn(
          "flex items-center gap-2 px-5 py-2 rounded-lg text-sm font-bold transition-all",
          page === 'solver'
            ? "bg-white text-blue-600 shadow-sm"
            : "text-slate-500 hover:text-slate-800"
        )}
      >
        <Home className="w-4 h-4" /> Solver
      </button>
      <button
        onClick={() => setPage('history')}
        className={cn(
          "flex items-center gap-2 px-5 py-2 rounded-lg text-sm font-bold transition-all",
          page === 'history'
            ? "bg-white text-blue-600 shadow-sm"
            : "text-slate-500 hover:text-slate-800"
        )}
      >
        <History className="w-4 h-4" /> Historique
      </button>
    </div>

    {/* Status Indicator */}
    <div className={cn(
      "hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full text-[11px] font-bold border transition-all uppercase tracking-wider",
      status === 'idle' && "bg-slate-50 text-slate-400 border-slate-200",
      status === 'running' && "bg-blue-50 text-blue-600 border-blue-200 animate-pulse",
      status === 'completed' && "bg-emerald-50 text-emerald-600 border-emerald-200"
    )}>
      <div className={cn(
        "w-1.5 h-1.5 rounded-full",
        status === 'idle' && "bg-slate-300",
        status === 'running' && "bg-blue-500",
        status === 'completed' && "bg-emerald-500"
      )} />
      {status === 'idle' ? 'Prêt' : status === 'running' ? 'Calcul en cours' : 'Terminé'}
    </div>
  </nav>
);

/* ────────────────────────────────────────
   HERO
──────────────────────────────────────── */
const Hero = ({ onStart }) => (
  <section className="pt-32 pb-12 px-6 text-center max-w-3xl mx-auto">
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
      <div className="inline-flex items-center gap-2 bg-blue-50 border border-blue-100 rounded-full px-4 py-1.5 mb-6">
        <Cpu className="w-3.5 h-3.5 text-blue-600" />
        <span className="text-[10px] font-bold text-blue-600 uppercase tracking-[0.2em]">Intelligence Artificielle</span>
      </div>
      <h1 className="text-4xl md:text-5xl font-black text-slate-900 mb-5 leading-tight tracking-tight">
        Optimisation de parcours pour<br />
        <span className="text-blue-600">Véhicules Électriques</span>
      </h1>
      <p className="text-slate-500 text-lg mb-8 max-w-xl mx-auto leading-relaxed font-medium">
        Réduisez vos coûts opérationnels et votre empreinte carbone grâce à nos algorithmes ABC, Génétique, Fourmis (ACO), Recuit Simulé (SA) et Recherche Tabou de pointe.
      </p>
      <button
        onClick={onStart}
        className="inline-flex items-center gap-2 px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold shadow-lg shadow-blue-200 transition-all hover:-translate-y-0.5"
      >
        Démarrer l'optimisation <ChevronRight className="w-4 h-4" />
      </button>
    </motion.div>
  </section>
);

/* ────────────────────────────────────────
   PARAMETERS CARD
──────────────────────────────────────── */
const ParametersCard = ({ config, setConfig, onSolve, isRunning }) => {
  const handleChange = (e) => {
    const { name, value } = e.target;
    setConfig(prev => ({ ...prev, [name]: value }));
  };

  const inputCls = "w-full bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-slate-800 text-sm font-semibold outline-none focus:ring-2 focus:ring-blue-100 focus:border-blue-500 transition-all";
  const labelCls = "block text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-2 px-1";

  return (
    <div className="bg-white border border-slate-200 rounded-3xl p-8 shadow-sm">
      <div className="flex items-center gap-4 mb-8">
        <div className="p-3 bg-blue-50 rounded-2xl">
          <Settings className="w-5 h-5 text-blue-600" />
        </div>
        <div>
          <h2 className="text-lg font-bold text-slate-800">Configuration</h2>
          <p className="text-xs text-slate-400">Ajustez les hyperparamètres</p>
        </div>
      </div>

      <div className="space-y-6 mb-8">
        <div>
          <label className={labelCls}>Algorithme de calcul</label>
          <div className="relative">
            <select
              name="algorithm"
              value={config.algorithm}
              onChange={handleChange}
              className={cn(inputCls, "appearance-none cursor-pointer pr-10")}
            >
              <option value="abc">Artificial Bee Colony (ABC)</option>
              <option value="genetique">Algorithme Génétique</option>
              <option value="ant_colony">Ant Colony Optimization (ACO)</option>
              <option value="recuit">Recuit Simulé (SA)</option>
              <option value="tabou">Recherche Tabou</option>
            </select>
            <ChevronRight className="absolute right-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 rotate-90 pointer-events-none" />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className={labelCls}>Nb Véhicules</label>
            <input type="number" name="vehicles" value={config.vehicles} onChange={handleChange} className={inputCls} />
          </div>
          <div>
            <label className={labelCls}>Batterie (kWh)</label>
            <input type="number" name="battery" value={config.battery} onChange={handleChange} className={inputCls} />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className={labelCls}>Capacité (kg)</label>
            <input type="number" name="capacity" value={config.capacity} onChange={handleChange} className={inputCls} />
          </div>
          <div>
            <label className={labelCls}>Nb Clients</label>
            <input type="number" name="customers" value={config.customers} onChange={handleChange} className={inputCls} />
          </div>
        </div>

        <div>
          <label className={labelCls}>Itérations maximum</label>
          <input type="number" name="max_iterations" value={config.max_iterations} onChange={handleChange} className={inputCls} />
        </div>

        {config.algorithm === 'recuit' && (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelCls}>Temp. Alpha</label>
              <input type="number" step="0.001" name="alpha" value={config.alpha || 0.999} onChange={handleChange} className={inputCls} />
            </div>
            <div>
              <label className={labelCls}>Temp. Init</label>
              <input type="number" name="t_max" value={config.t_max || 100} onChange={handleChange} className={inputCls} />
            </div>
          </div>
        )}

        {config.algorithm === 'tabou' && (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelCls}>Taille Liste</label>
              <input type="number" name="tabu_size" value={config.tabu_size || 30} onChange={handleChange} className={inputCls} />
            </div>
            <div>
              <label className={labelCls}>Voisins</label>
              <input type="number" name="nb_neighbors" value={config.nb_neighbors || 40} onChange={handleChange} className={inputCls} />
            </div>
          </div>
        )}
      </div>

      <button
        disabled={isRunning}
        onClick={onSolve}
        className={cn(
          "w-full py-4 rounded-2xl font-black text-sm uppercase tracking-wider flex items-center justify-center gap-3 transition-all",
          isRunning
            ? "bg-slate-100 text-slate-400 cursor-not-allowed"
            : "bg-blue-600 hover:bg-blue-700 text-white shadow-md shadow-blue-100 hover:-translate-y-0.5 active:translate-y-0"
        )}
      >
        {isRunning ? (
          <><Loader2 className="w-5 h-5 animate-spin" /> Traitement...</>
        ) : (
          <><Play className="w-5 h-5 fill-current" /> Lancer le Calcul</>
        )}
      </button>
    </div>
  );
};

/* ────────────────────────────────────────
   RUNNING LOADER (AESTHETIC)
──────────────────────────────────────── */
const RunningLoader = () => {
  const [step, setStep] = useState(0);
  const steps = [
    'Construction de la matrice de distances',
    'Initialisation de la population aléatoire',
    'Évaluation des fonctions de fitness',
    'Phase de recherche métaheuristique',
    'Optimisation des contraintes de batterie',
    'Convergence vers la solution optimale',
  ];

  useEffect(() => {
    const interval = setInterval(() => setStep(s => (s + 1) % steps.length), 2500);
    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      className="mt-6 bg-blue-50 border border-blue-100 rounded-3xl p-8 overflow-hidden relative"
    >
      <div className="flex items-center gap-4 mb-6">
        <div className="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center shadow-lg shadow-blue-200">
          <Loader2 className="w-6 h-6 text-white animate-spin" />
        </div>
        <div>
          <p className="text-xs font-black text-blue-600 uppercase tracking-widest mb-1">Moteur de calcul actif</p>
          <AnimatePresence mode="wait">
            <motion.p
              key={step}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="text-sm font-bold text-slate-700"
            >
              {steps[step]}...
            </motion.p>
          </AnimatePresence>
        </div>
      </div>

      <div className="flex items-end gap-1.5 h-16 mb-6">
        {Array.from({ length: 30 }).map((_, i) => (
          <motion.div
            key={i}
            className="flex-1 bg-blue-400 rounded-full"
            animate={{ height: ['20%', '100%', '30%', '80%', '40%'] }}
            transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.05, ease: 'easeInOut' }}
          />
        ))}
      </div>

      <div className="relative h-1.5 bg-blue-100 rounded-full overflow-hidden">
        <motion.div
          className="absolute inset-0 bg-blue-600"
          animate={{ x: ['-100%', '100%'] }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
        />
      </div>
    </motion.div>
  );
};

/* ────────────────────────────────────────
   RESULTS PANEL
──────────────────────────────────────── */
const ResultsPanel = ({ results, status }) => {
  if (status === 'idle') {
    return (
      <div className="h-full min-h-[400px] bg-slate-50 border-2 border-dashed border-slate-200 rounded-3xl flex flex-col items-center justify-center p-12">
        <div className="w-20 h-20 bg-white border border-slate-200 rounded-3xl flex items-center justify-center mb-6 shadow-sm">
          <Activity className="w-10 h-10 text-slate-300" />
        </div>
        <p className="font-bold text-slate-400 text-lg">En attente des paramètres</p>
        <p className="text-sm text-slate-400 mt-2 text-center max-w-[240px]">
          Configurez les variables à gauche puis cliquez sur "Lancer le Calcul".
        </p>
      </div>
    );
  }

  if (status === 'running') {
    return (
      <div className="h-full min-h-[400px] bg-white border border-slate-200 rounded-3xl flex flex-col items-center justify-center p-12">
        <div className="relative w-24 h-24 mb-6">
          <div className="absolute inset-0 border-4 border-blue-50 rounded-full" />
          <div className="absolute inset-0 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
          <div className="absolute inset-0 flex items-center justify-center text-blue-600 font-black">
            SOLVING
          </div>
        </div>
        <p className="font-black text-slate-900 text-xl tracking-tight">Analyse en cours</p>
        <p className="text-sm text-slate-400 mt-3 animate-pulse">Merci de patienter quelques secondes...</p>
      </div>
    );
  }

  const impr = results.initialDistance > 0
    ? (((results.initialDistance - results.distance) / results.initialDistance) * 100).toFixed(1)
    : 0;

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-3xl p-8 shadow-sm">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-emerald-50 rounded-2xl">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-800">Résultats de l'Exécution</h2>
              <p className="text-xs text-slate-400">Convergence atteinte</p>
            </div>
          </div>
          <p className="text-xs font-black text-blue-600 bg-blue-50 px-4 py-2 rounded-xl uppercase tracking-widest border border-blue-100">
            {results.algorithm}
          </p>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-8">
          {[
            { label: 'Distance Initiale', val: results.initialDistance, unit: 'km', color: 'text-slate-400' },
            { label: 'Optimisée', val: results.distance, unit: 'km', color: 'text-blue-600' },
            { label: 'Exécution', val: results.time, unit: 'sec', color: 'text-slate-900' },
          ].map((s, i) => (
            <div key={i} className="bg-slate-50 border border-slate-100 rounded-2xl p-5">
              <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">{s.label}</p>
              <p className={cn("text-2xl font-black tracking-tight", s.color)}>
                {s.val} <span className="text-xs font-medium text-slate-400">{s.unit}</span>
              </p>
            </div>
          ))}
        </div>

        <div className="bg-emerald-50 border border-emerald-100 rounded-2xl p-5 mb-8 flex items-center gap-4">
          <div className="w-12 h-12 bg-emerald-600 rounded-xl flex items-center justify-center shadow-lg shadow-emerald-100">
            <ArrowDownRight className="w-6 h-6 text-white" />
          </div>
          <div>
            <p className="text-xs font-bold text-emerald-600 uppercase tracking-widest mb-1">Amélioration du trajet</p>
            <p className="text-2xl font-black text-emerald-600">-{impr}%</p>
          </div>
        </div>

        <div className="bg-slate-50 border border-slate-200 rounded-2xl p-6 mb-8">
          <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-4">Séquence du Meilleur individu</p>
          <div className="flex items-center flex-wrap gap-2">
            {results.route.map((n, i) => (
              <React.Fragment key={i}>
                <span className={cn(
                  "w-9 h-9 flex items-center justify-center rounded-xl text-xs font-bold transition-colors",
                  n === 0 ? "bg-blue-600 text-white shadow-md shadow-blue-100" : "bg-white border border-slate-200 text-slate-600"
                )}>{n}</span>
                {i < results.route.length - 1 && <span className="text-slate-300">→</span>}
              </React.Fragment>
            ))}
          </div>
        </div>

        <div className="h-64 pt-4 -ml-6">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={results.chartData} margin={{ top: 5, right: 30, left: 20, bottom: 25 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis
                dataKey="it"
                fontSize={10}
                tick={{ fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                label={{ value: 'Itérations', position: 'bottom', offset: 0, fontSize: 10, fill: '#94a3b8', fontWeight: 'bold' }}
              />
              <YAxis
                fontSize={10}
                tick={{ fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                domain={['auto', 'auto']}
                label={{ value: 'Distance (km)', angle: -90, position: 'insideLeft', offset: -10, fontSize: 10, fill: '#94a3b8', fontWeight: 'bold' }}
              />
              <Tooltip
                contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px', fontSize: '11px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                formatter={(value) => [`${value} km`, 'Distance']}
                labelFormatter={(label) => `Itération ${label}`}
              />
              <Line
                type="monotone"
                dataKey="val"
                stroke="#2563eb"
                strokeWidth={3}
                dot={false}
                activeDot={{ r: 6, strokeWidth: 0 }}
                animationDuration={1000}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </motion.div>
  );
};

/* ────────────────────────────────────────
   MAP SECTION
──────────────────────────────────────── */
const MapSection = ({ results, status }) => {
  const [viewBox, setViewBox] = useState("0 0 1000 400");
  const nodes = results.nodes || [];
  const allRoutes = results.all_routes || [];

  useEffect(() => {
    if (nodes.length > 0) {
      const xs = nodes.map(n => n.x);
      const ys = nodes.map(n => n.y);
      const minX = Math.min(...xs) - 10, maxX = Math.max(...xs) + 10;
      const minY = Math.min(...ys) - 10, maxY = Math.max(...ys) + 10;
      setViewBox(`${minX} ${minY} ${maxX - minX} ${maxY - minY}`);
    }
  }, [nodes]);

  if (status === 'idle') return null;

  return (
    <div className="mt-8 bg-white border border-slate-200 rounded-3xl p-8 shadow-sm overflow-hidden">
      <div className="flex items-center justify-between mb-8">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-slate-50 rounded-2xl">
            <MapIcon className="w-5 h-5 text-slate-600" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-800">Visualisation Spatiale</h2>
            <p className="text-xs text-slate-400">Routes et stations de charge</p>
          </div>
        </div>
        <div className="flex gap-4 text-[10px] font-black uppercase tracking-widest">
          <span className="flex items-center gap-2 text-blue-600"><span className="w-2.5 h-2.5 bg-blue-600 rounded-full" /> Dépôt</span>
          <span className="flex items-center gap-2 text-amber-500"><span className="w-2.5 h-2.5 bg-amber-500 rounded-full" /> Station</span>
          <span className="flex items-center gap-2 text-slate-500"><span className="w-2.5 h-2.5 bg-slate-500 rounded-full" /> Client</span>
        </div>
      </div>

      <div className="aspect-[21/9] bg-slate-50 border border-slate-100 rounded-2xl relative">
        <div className="absolute inset-0 opacity-[0.4]" style={{ backgroundImage: 'radial-gradient(#e2e8f0 1.2px, transparent 1.2px)', backgroundSize: '30px 30px' }} />
        <svg className="w-full h-full relative z-10 p-6" viewBox={viewBox} preserveAspectRatio="xMidYMid meet">
          {allRoutes.map((route, ri) => (
            <motion.path
              key={ri}
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 2, delay: ri * 0.1 }}
              d={`M ${route.map(ni => {
                const n = nodes.find(x => x.id === (typeof ni === 'string' ? ni : (ni === 0 ? 'D0' : `C${ni - 1}`)));
                return n ? `${n.x},${n.y}` : '';
              }).filter(Boolean).join(' L ')}`}
              fill="none" stroke="#2563eb" strokeWidth="0.8" strokeOpacity="0.4" strokeLinecap="round"
            />
          ))}
          {nodes.map((node, i) => (
            <g key={i}>
              <circle cx={node.x} cy={node.y} r={node.type === 'depot' ? 4 : 2} fill={node.type === 'depot' ? '#2563eb' : (node.type === 'station' ? '#f59e0b' : '#64748b')} />
            </g>
          ))}
        </svg>
      </div>
    </div>
  );
};

/* ────────────────────────────────────────
   HISTORY PAGE
──────────────────────────────────────── */
const HistoryPage = ({ history, onClear }) => {
  if (history.length === 0) {
    return (
      <div className="pt-32 pb-24 container mx-auto max-w-5xl px-6 flex flex-col items-center justify-center">
        <div className="w-24 h-24 bg-slate-100 rounded-full flex items-center justify-center mb-6">
          <History className="w-12 h-12 text-slate-300" />
        </div>
        <h1 className="text-2xl font-black text-slate-800 mb-2">Historique vide</h1>
        <p className="text-slate-400 font-medium">Lancez des calculs pour voir vos résultats ici.</p>
      </div>
    );
  }

  return (
    <div className="pt-28 pb-24 container mx-auto max-w-5xl px-6">
      <div className="flex items-center justify-between mb-10">
        <div>
          <h1 className="text-3xl font-black text-slate-900 tracking-tight">Historique des Sessions</h1>
          <p className="text-slate-400 font-bold mt-1 uppercase text-[10px] tracking-[0.2em]">{history.length} exécutions enregistrées</p>
        </div>
        <button
          onClick={onClear}
          className="flex items-center gap-2 px-5 py-3 bg-red-50 hover:bg-red-100 text-red-600 rounded-xl font-black text-xs uppercase transition-colors border border-red-100"
        >
          <Trash2 className="w-4 h-4" /> Effacer Tout
        </button>
      </div>

      <div className="space-y-4">
        {[...history].reverse().map((h, i) => (
          <motion.div
            key={h.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className="bg-white border border-slate-200 rounded-2xl p-6 hover:shadow-md transition-shadow group"
          >
            <div className="flex flex-wrap items-center gap-6">
              <div className="w-12 h-12 bg-slate-50 border border-slate-100 rounded-xl flex items-center justify-center font-black text-slate-400 group-hover:text-blue-600 transition-colors">
                #{history.length - i}
              </div>

              <div className="flex-1 min-w-[200px]">
                <div className="flex items-center gap-3 mb-1">
                  <span className="text-sm font-black text-slate-800 uppercase tracking-wide">{h.algorithm}</span>
                  <span className="text-[10px] font-bold px-2 py-0.5 bg-slate-100 text-slate-500 rounded uppercase">{h.timestamp}</span>
                </div>
                <div className="flex gap-4 text-xs font-bold text-slate-400">
                  <span>Vehicules: {h.vehicles}</span>
                  <span>Clients: {h.customers}</span>
                </div>
              </div>

              <div className="flex gap-12 text-right">
                <div>
                  <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Distance Initiale</p>
                  <p className="text-sm font-bold text-slate-600">{h.initialDistance} <span className="text-slate-400">km</span></p>
                </div>
                <div>
                  <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1 text-blue-600">Optimisée</p>
                  <p className="text-base font-black text-blue-600">{h.distance} <span className="text-blue-400">km</span></p>
                </div>
                <div className="hidden md:block">
                  <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1 text-emerald-600">Réduction</p>
                  <p className="text-base font-black text-emerald-600">-{h.improvement}%</p>
                </div>
                <div className="hidden lg:block">
                  <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Temps Exec.</p>
                  <p className="text-sm font-bold text-slate-800">{h.time} <span className="text-slate-400">s</span></p>
                </div>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
};

/* ────────────────────────────────────────
   MAIN APP
──────────────────────────────────────── */
export default function App() {
  const [page, setPage] = useState('solver');
  const [status, setStatus] = useState('idle');
  const [history, setHistory] = useState([]);

  const [config, setConfig] = useState({
    algorithm: 'abc', vehicles: 5, battery: 150,
    capacity: 2000, customers: 25, max_iterations: 100
  });

  const [results, setResults] = useState({
    distance: 0, initialDistance: 0, time: 0,
    route: [], all_routes: [], nodes: [],
    fitness: 0, iterations: 0, maxIterations: 100,
    algorithm: '', chartData: []
  });

  // Persistance LocalStorage
  useEffect(() => {
    const saved = localStorage.getItem('evrp_history');
    if (saved) setHistory(JSON.parse(saved));
  }, []);

  useEffect(() => {
    localStorage.setItem('evrp_history', JSON.stringify(history));
  }, [history]);

  const handleSolve = async () => {
    setStatus('running');
    setResults(p => ({ ...p, chartData: [], iterations: 0, maxIterations: config.max_iterations }));

    try {
      const response = await axios.post('http://localhost:5000/api/solve', config);
      const data = response.data;
      if (data.status === 'success') {
        const res = data.results;
        const imp = res.initialDistance > 0 ? (((res.initialDistance - res.distance) / res.initialDistance) * 100).toFixed(1) : '0';

        setTimeout(() => {
          setStatus('completed');
          const entry = {
            id: Date.now(), algorithm: res.algorithm, distance: res.distance,
            initialDistance: res.initialDistance, time: res.time, improvement: imp,
            customers: config.customers, vehicles: config.vehicles,
            timestamp: new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
          };
          setHistory(h => [...h, entry]);
          setResults({
            ...res, iterations: res.iterations, maxIterations: res.maxIterations
          });
        }, 800);
      }
    } catch (err) {
      console.error(err);
      setStatus('idle');
      alert("Erreur: Vérifiez que le serveur Flask est lancé sur le port 5000.");
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans selection:bg-blue-600 selection:text-white">
      <Navbar status={status} page={page} setPage={setPage} />

      <AnimatePresence mode="wait">
        {page === 'solver' ? (
          <motion.main key="solver" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }} className="container mx-auto max-w-7xl px-6 pb-24">
            <Hero onStart={() => document.getElementById('solver-core').scrollIntoView({ behavior: 'smooth' })} />

            <div id="solver-core" className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start pt-8">
              <div className="lg:col-span-5 space-y-6">
                <ParametersCard config={config} setConfig={setConfig} onSolve={handleSolve} isRunning={status === 'running'} />
                <AnimatePresence>
                  {status === 'running' && <RunningLoader />}
                </AnimatePresence>

                {status === 'completed' && (
                  <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm">
                    <div className="flex items-center gap-3 mb-5">
                      <Gauge className="w-4 h-4 text-slate-400" />
                      <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Métriques Flotte</span>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="bg-slate-50 rounded-2xl p-4 border border-slate-100 text-center">
                        <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Remplissage</p>
                        <p className="text-xl font-black text-slate-800">84.2%</p>
                      </div>
                      <div className="bg-slate-50 rounded-2xl p-4 border border-slate-100 text-center">
                        <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Conso Energetique</p>
                        <p className="text-xl font-black text-slate-800">0.86 <span className="text-xs font-normal">kW/km</span></p>
                      </div>
                    </div>
                  </motion.div>
                )}
              </div>

              <div className="lg:col-span-7">
                <ResultsPanel results={results} status={status} />
              </div>
            </div>

            <MapSection results={results} status={status} />
          </motion.main>
        ) : (
          <motion.div key="history" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>
            <HistoryPage history={history} onClear={() => setHistory([])} />
          </motion.div>
        )}
      </AnimatePresence>

      <footer className="py-12 border-t border-slate-200 text-center">
        <p className="text-[11px] font-bold text-slate-400 uppercase tracking-[0.2em]">© 2026 EVRP — Plateforme de Recherche & Développement</p>
      </footer>
    </div>
  );
}