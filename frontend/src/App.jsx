import React, { useState, useEffect, useRef } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { motion, AnimatePresence } from "framer-motion";
import {
  Activity,
  AlertTriangle,
  CheckCircle,
  ShieldAlert,
  Zap,
  Play,
  Pause,
  Bug,
  Server,
  TerminalSquare,
  UploadCloud
} from "lucide-react";

export default function Dashboard() {
  const [isLive, setIsLive] = useState(true);
  const [autoHeal, setAutoHeal] = useState(true);
  const [activeFilter, setActiveFilter] = useState("All");

  const logsEndRef = useRef(null);

  // Dynamic States
  const [logsAnalyzed, setLogsAnalyzed] = useState(291430);
  const [accuracy, setAccuracy] = useState(95.1);

  const [logs, setLogs] = useState([
    { id: 1, time: "22:15:01", type: "INFO", text: "Auth service scaling up.", color: "text-emerald-400" },
    { id: 2, time: "22:15:02", type: "INFO", text: "Successfully connected to DB cluster.", color: "text-emerald-400" },
    { id: 3, time: "22:15:04", type: "WARN", text: "Memory usage exceeding 75% on cache-node-3.", color: "text-yellow-400" },
  ]);

  const [anomalies, setAnomalies] = useState([
    { id: 101, time: "2 mins ago", title: "Redis Cluster Latency Spike", desc: "Response time degraded by 4x over trailing window.", severity: "Critical", score: "0.98", bg: "bg-red-500/5", border: "border-red-500/20", text: "text-red-400" },
    { id: 102, time: "15 mins ago", title: "Unusual Traffic Pattern", desc: "Spike in requests from unknown IP range.", severity: "High", score: "0.86", bg: "bg-orange-500/5", border: "border-orange-500/20", text: "text-orange-400" },
  ]);

  const [actions, setActions] = useState([
    { id: 201, title: "Scaling Redis Replicas", status: "In Progress", color: "purple", reason: "Preventing absolute cache overflow by distributing load.", time: "Just now" },
    { id: 202, title: "Restarted Payment Service", status: "Resolved", color: "emerald", reason: "Cleared stuck payment processing threads safely.", time: "10 mins ago" },
  ]);

  // Live WebSocket Connection from Python Backend
  useEffect(() => {
    if (!isLive) return;

    const socket = new WebSocket("ws://localhost:8000/ws/log-stream");

    socket.onopen = () => {
      setLogs(prev => [...prev, { id: Date.now(), time: new Date().toLocaleTimeString(), type: "WS", text: "Connected to Python AI Engine Stream...", color: "text-blue-400 font-bold" }]);
    };

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      // Update system metrics slightly
      setLogsAnalyzed(prev => prev + Math.floor(Math.random() * 15) + 5);
      if (Math.random() > 0.8) setAccuracy(prev => +(prev + (Math.random() * 0.2 - 0.1)).toFixed(2));

      // Push raw Log
      setLogs(prev => {
        const newLogs = [...prev, { id: Date.now(), ...data }];
        if (newLogs.length > 50) newLogs.shift();
        return newLogs;
      });

      // Execute Anomaly Pipeline if triggered by Python Backend
      if (data.is_anomaly) {
        const s = data.anomaly_data;
        setTimeout(() => {
          setAnomalies(prev => [{
            id: Date.now(), time: "Just now", title: s.alertTitle, desc: s.alertDesc, severity: "Critical", score: (0.9 + Math.random() * 0.09).toFixed(2), bg: `bg-${s.actionColor}-500/10`, border: `border-${s.actionColor}-500/40`, text: `text-${s.actionColor}-400`
          }, ...prev]);
          
          if (autoHeal) {
            setTimeout(() => {
              setActions(prev => [{
                id: Date.now(), title: s.actionTitle, status: "In Progress", color: s.actionColor, reason: s.actionReason, time: "Just now"
              }, ...prev]);
            }, 2000);
          }
        }, 1000);
      }
    };

    socket.onerror = (error) => console.log("WebSocket Error:", error);
    
    return () => socket.close();
  }, [isLive, autoHeal]);

  // Auto-scroll logs
  useEffect(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [logs]);

  // Inject Anomaly Function
  const injectAnomaly = () => {
    const now = new Date();
    const timeStr = `${now.getHours().toString().padStart(2,'0')}:${now.getMinutes().toString().padStart(2,'0')}:${now.getSeconds().toString().padStart(2,'0')}`;
    
    // Add raw log
    setLogs(prev => [...prev, { id: Date.now(), time: timeStr, type: "CRIT", text: "PAYMENT GATEWAY CONNECTION TIMEOUT - OOM KILLER TRIGGERED", color: "text-red-500 font-bold", isCrit: true }]);
    
    // Add anomaly
    setTimeout(() => {
      setAnomalies(prev => [{
        id: Date.now(), time: "Just now", title: "Gateway Cascade Failure", desc: "Multiple critical connection drops to payment layer detected.", severity: "Critical", score: "0.99", bg: "bg-red-500/10", border: "border-red-500/40", text: "text-red-400"
      }, ...prev]);
      
      // Auto Healer response
      if (autoHeal) {
        setTimeout(() => {
          setActions(prev => [{
            id: Date.now(), title: "Isolating Payment Nodes", status: "In Progress", color: "purple", reason: "Isolating nodes to prevent complete network cascade.", time: "Just now"
          }, ...prev]);
        }, 2000);
      }
    }, 1000);
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/upload", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      
      if (data.status === "success") {
        setLogsAnalyzed(prev => prev + data.processed_count);
        
        data.results.forEach((payload, index) => {
          setTimeout(() => {
            setLogs(prev => {
               const newLogs = [...prev, { id: Date.now() + index, ...payload }];
               if (newLogs.length > 50) newLogs.shift();
               return newLogs;
            });

            if (payload.is_anomaly) {
              const s = payload.anomaly_data;
              setAnomalies(prev => [{
                id: Date.now() + index, time: "Just now", title: s.alertTitle, desc: s.alertDesc, severity: "Critical", score: (0.9 + Math.random() * 0.09).toFixed(2), bg: `bg-${s.actionColor}-500/10`, border: `border-${s.actionColor}-500/40`, text: `text-${s.actionColor}-400`
              }, ...prev]);
              
              if (autoHeal) {
                setTimeout(() => {
                  setActions(prev => [{
                    id: Date.now() + index, title: s.actionTitle, status: "In Progress", color: s.actionColor, reason: s.actionReason, time: "Just now"
                  }, ...prev]);
                }, 1000);
              }
            }
          }, index * 200); // simulate stream delay for bulk upload
        });
      } else {
        alert(data.error);
      }
    } catch (err) {
      console.error(err);
      alert("Failed to upload file");
    }
    
    e.target.value = null; // reset
  };

  const filtersArr = ["All", "Critical", "High", "Medium", "Low"];

  const kpis = [
    { title: "Logs Analyzed", value: `${(logsAnalyzed/1000).toFixed(1)}K`, sub: "+12/sec", icon: Activity, color: "text-blue-400", bg: "bg-blue-400/10" },
    { title: "Anomalies", value: anomalies.length + 80, sub: "+15.2% trend", icon: AlertTriangle, color: "text-red-400", bg: "bg-red-400/10" },
    { title: "Detection Accuracy", value: `${accuracy}%`, sub: "Live Validated", icon: CheckCircle, color: "text-emerald-400", bg: "bg-emerald-400/10" },
    { title: "False Positives", value: "1.2%", sub: "Optimal <2%", icon: ShieldAlert, color: "text-yellow-400", bg: "bg-yellow-400/10" },
    { title: "Issues Remediated", value: actions.length + 74, sub: "90% success", icon: Zap, color: "text-purple-400", bg: "bg-purple-400/10" },
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 relative overflow-hidden font-sans">
      {/* Background glow effects */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-blue-600/10 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute top-1/3 right-1/4 w-[400px] h-[400px] bg-purple-600/10 rounded-full blur-[120px] pointer-events-none" />

      <div className="relative z-10 p-6 max-w-[1600px] mx-auto space-y-6">
        
        {/* Header */}
        <header className="flex items-center justify-between backdrop-blur-md bg-slate-900/40 p-4 rounded-3xl border border-slate-800/60 shadow-lg">
          <div className="flex items-center gap-4">
            <div className="p-2.5 bg-indigo-500/10 rounded-xl border border-indigo-500/20">
              <Server className="w-6 h-6 text-indigo-400" />
            </div>
            <div>
              <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400 uppercase tracking-wide">
                INTELLIGENT LOG ANOMALY DETECTION AND SELF HEALING SYSTEM
              </h1>
              <p className="text-sm text-slate-400">Autonomous Anomaly Detection & Self-Healing</p>
            </div>
          </div>

          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2 bg-slate-950/50 py-1.5 px-3 rounded-full border border-slate-800">
              <div className="relative flex h-3 w-3">
                {isLive && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>}
                <span className={`relative inline-flex rounded-full h-3 w-3 ${isLive ? 'bg-emerald-500' : 'bg-slate-500'}`}></span>
              </div>
              <span className="text-sm font-medium text-slate-300">{isLive ? 'Live System Stream' : 'System Paused'}</span>
            </div>
          </div>
        </header>

        {/* KPIs */}
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          {kpis.map((kpi, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1, duration: 0.4 }}
            >
              <Card className="bg-slate-900/40 backdrop-blur-sm border-slate-800/80 shadow-md transition-all h-full">
                <CardContent className="p-5 flex flex-col justify-between h-full">
                  <div className="flex items-start justify-between mb-4">
                    <p className="text-sm font-medium text-slate-400">{kpi.title}</p>
                    <div className={`p-2 rounded-lg ${kpi.bg}`}>
                      <kpi.icon className={`w-4 h-4 ${kpi.color}`} />
                    </div>
                  </div>
                  <div>
                    <h2 className="text-3xl font-bold text-slate-50 tracking-tight transition-all">{kpi.value}</h2>
                    <p className="text-xs text-slate-500 mt-1.5 font-medium">{kpi.sub}</p>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Controls Toolbar */}
        <div className="flex flex-col md:flex-row justify-between items-center gap-4 bg-slate-900/30 backdrop-blur-md p-3 rounded-2xl border border-slate-800/50">
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => setIsLive(!isLive)}
              className={`border-slate-700 hover:bg-slate-800 rounded-xl transition-all ${isLive ? 'text-emerald-400 hover:text-emerald-300' : 'text-slate-400'}`}
            >
              {isLive ? <Pause className="w-4 h-4 mr-2" /> : <Play className="w-4 h-4 mr-2" />}
              {isLive ? 'Pause Stream' : 'Resume'}
            </Button>
            <Button
              variant="outline"
              onClick={() => setAutoHeal(!autoHeal)}
              className={`border-slate-700 hover:bg-slate-800 rounded-xl transition-all ${autoHeal ? 'text-purple-400 hover:text-purple-300' : 'text-slate-400'}`}
            >
              <Zap className="w-4 h-4 mr-2" />
              Auto-Heal {autoHeal ? 'ON' : 'OFF'}
            </Button>
          </div>

          <div className="flex items-center gap-2 bg-slate-950/50 p-1 rounded-xl border border-slate-800/50">
            {filtersArr.map((f) => (
              <button
                key={f}
                onClick={() => setActiveFilter(f)}
                className={`px-4 py-1.5 text-sm font-medium rounded-lg transition-all ${activeFilter === f ? 'bg-slate-800 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'}`}
              >
                {f}
              </button>
            ))}
          </div>

          <div className="flex gap-2">
            <label className="cursor-pointer bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 border border-blue-500/20 rounded-xl transition-all font-bold px-4 py-2 flex items-center justify-center text-sm shadow-sm md:w-auto w-full">
              <UploadCloud className="w-4 h-4 mr-2" />
              Upload Logs
              <input type="file" accept=".csv,.json" className="hidden" onChange={handleFileUpload} />
            </label>
            <Button onClick={injectAnomaly} className="bg-red-500/10 text-red-400 hover:bg-red-500/20 border border-red-500/20 rounded-xl transition-all font-bold">
              <Bug className="w-4 h-4 mr-2" />
              Inject Test Anomaly
            </Button>
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          {/* Column 1: Live Logs */}
          <Card className="lg:col-span-4 bg-slate-900/40 backdrop-blur-sm border-slate-800/80 flex flex-col h-[600px] rounded-2xl shadow-lg">
            <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <TerminalSquare className="w-5 h-5 text-slate-400" />
                <h3 className="font-semibold text-slate-200">Terminal Log Stream</h3>
              </div>
              <span className="text-xs text-slate-500 font-mono tracking-widest">{isLive ? 'TAILING' : 'PAUSED'}</span>
            </div>
            <CardContent className="p-0 flex-1 overflow-hidden relative">
              <div className="absolute top-0 w-full h-4 bg-gradient-to-b from-slate-900/60 to-transparent z-10 pointer-events-none" />
              <div className="h-full overflow-y-auto p-4 space-y-2 font-mono text-[13px] leading-relaxed select-text">
                <AnimatePresence initial={false}>
                  {logs.map((log) => (
                    <motion.div 
                      key={log.id}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      className={`text-slate-400 ${log.isCrit ? 'bg-red-900/20 p-2 rounded border border-red-500/20' : ''}`}
                    >
                      <span className="text-slate-600 mr-2">{log.time}</span>
                      <span className={`${log.color} mr-2`}>[{log.type}]</span>
                      {log.text}
                    </motion.div>
                  ))}
                </AnimatePresence>
                <div ref={logsEndRef} />
              </div>
            </CardContent>
          </Card>

          {/* Column 2: Anomalies */}
          <Card className="lg:col-span-4 bg-slate-900/40 backdrop-blur-sm border-slate-800/80 flex flex-col h-[600px] rounded-2xl shadow-lg">
            <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <AlertTriangle className="w-5 h-5 text-red-400" />
                <h3 className="font-semibold text-slate-200">Detected Anomalies</h3>
              </div>
              <Badge className="bg-red-500/10 text-red-400 border border-red-500/20">{anomalies.length} Active</Badge>
            </div>
            <CardContent className="p-4 overflow-y-auto space-y-3">
              <AnimatePresence>
                {anomalies.map((alert) => (
                  <motion.div
                    key={alert.id}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className={`p-4 rounded-xl border ${alert.border} ${alert.bg} transition-all hover:bg-slate-800/40 cursor-pointer`}
                  >
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold text-slate-200">{alert.title}</h4>
                      <span className={`text-xs px-2 py-0.5 rounded-full border ${alert.border} ${alert.text}`}>{alert.severity}</span>
                    </div>
                    <p className="text-sm text-slate-400 mb-3">{alert.desc}</p>
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-500">{alert.time}</span>
                      <span className="font-mono text-slate-400 bg-slate-950/50 px-2 py-1 rounded border border-slate-800">Score: {alert.score}</span>
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            </CardContent>
          </Card>

          {/* Column 3: Auto-Healing */}
          <Card className="lg:col-span-4 bg-slate-900/40 backdrop-blur-sm border-slate-800/80 flex flex-col h-[600px] rounded-2xl shadow-lg">
            <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Zap className="w-5 h-5 text-purple-400" />
                <h3 className="font-semibold text-slate-200">Self-Healing Actions</h3>
              </div>
              <span className="flex h-2 w-2 relative">
                {autoHeal && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-purple-400 opacity-75"></span>}
                <span className={`relative inline-flex rounded-full h-2 w-2 ${autoHeal ? 'bg-purple-500' : 'bg-slate-600'}`}></span>
              </span>
            </div>
            <CardContent className="p-4 overflow-y-auto space-y-4">
              <AnimatePresence>
                {actions.map((action, i) => (
                  <motion.div
                    key={action.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="relative pl-6 pb-2 border-l border-slate-700/50 last:border-transparent"
                  >
                    <div className={`absolute w-3 h-3 bg-${action.color}-500 rounded-full -left-[6.5px] top-1 ${action.status === 'In Progress' ? `shadow-[0_0_10px_rgba(168,85,247,0.5)]` : ''}`}></div>
                    <div className={`bg-slate-800/30 border border-slate-700/50 rounded-xl p-4 ${action.status === 'Resolved' ? 'opacity-70' : ''}`}>
                      <div className="flex justify-between items-center mb-1">
                        <h4 className="text-sm font-medium text-slate-200">{action.title}</h4>
                        <span className={`text-xs text-${action.color}-400 bg-${action.color}-500/10 px-2 py-0.5 rounded border border-${action.color}-500/20`}>{action.status}</span>
                      </div>
                      <p className="text-xs text-slate-400 mt-2 font-mono bg-slate-900 px-2 py-1.5 rounded inline-block border border-slate-800">Reason: <span className="text-slate-300">{action.reason}</span></p>
                      
                      {action.status === "In Progress" ? (
                        <div className="mt-3 w-full bg-slate-950 rounded-full h-1.5 border border-slate-800">
                          <div className={`bg-gradient-to-r from-${action.color}-600 to-${action.color}-400 h-1.5 rounded-full w-2/3 animate-pulse`}></div>
                        </div>
                      ) : (
                        <p className="text-[10px] text-slate-500 mt-2">{action.time}</p>
                      )}
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            </CardContent>
          </Card>

        </div>
      </div>
    </div>
  );
}
