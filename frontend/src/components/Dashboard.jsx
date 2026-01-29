import React from 'react';
import { motion } from 'framer-motion';
import { CloudUpload, ShieldCheck, ShieldAlert, Cpu, Fingerprint, FileText, ChevronRight } from 'lucide-react';
import { Bar } from 'react-chartjs-2';

const Dashboard = ({ analysis, onUpload, reset, showReport, loading }) => {
    const [showHeatmap, setShowHeatmap] = React.useState(false);
    const [opacity, setOpacity] = React.useState(0.5);

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[60vh]">
                <div className="relative w-24 h-24">
                    <motion.div
                        animate={{ rotate: 360 }}
                        transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                        className="absolute inset-0 rounded-full border-2 border-forensic-accent/20 border-t-forensic-accent shadow-glow"
                    />
                    <div className="absolute inset-0 flex items-center justify-center">
                        <Cpu className="text-forensic-accent w-8 h-8 animate-pulse" />
                    </div>
                </div>
                <p className="mt-8 text-sm font-mono tracking-[0.3em] text-forensic-accent animate-pulse">
                    EXTRACTING SIGNAL ARTIFACTS
                </p>
            </div>
        );
    }

    if (!analysis) {
        return (
            <div className="max-w-4xl mx-auto py-12">
                <div className="text-center mb-12">
                    <motion.h2
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="text-4xl md:text-5xl font-bold mb-4 tracking-tight"
                    >
                        Digital Trust <span className="text-forensic-accent">Verified.</span>
                    </motion.h2>
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.1 }}
                        className="text-forensic-text-secondary text-lg"
                    >
                        Analyze images for AI-generated artifacts using advanced forensic signal processing.
                    </motion.p>
                </div>

                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: 0.2 }}
                    className="relative group"
                >
                    <div className="absolute -inset-1 bg-gradient-to-r from-forensic-accent/50 to-purple-500/50 rounded-2xl blur opacity-25 group-hover:opacity-40 transition duration-1000"></div>
                    <div
                        className="relative forensic-card bg-forensic-bg/80 backdrop-blur-sm border-2 border-dashed border-forensic-border hover:border-forensic-accent/50 p-16 flex flex-col items-center cursor-pointer transition-all"
                        onDragOver={(e) => e.preventDefault()}
                        onDrop={(e) => { e.preventDefault(); onUpload(e); }}
                        onClick={() => document.getElementById('file-input').click()}
                    >
                        <div className="p-6 bg-forensic-accent/10 rounded-full mb-6 group-hover:scale-110 transition-transform">
                            <CloudUpload className="text-forensic-accent w-12 h-12" />
                        </div>
                        <h3 className="text-xl font-semibold mb-2">Drop forensic artifact here</h3>
                        <p className="text-forensic-text-muted mb-8 text-sm font-mono">
                            SUPPORTED: PNG, JPG, TIFF // MAX 16MB
                        </p>
                        <input
                            type="file"
                            id="file-input"
                            hidden
                            onChange={onUpload}
                            accept="image/*"
                        />
                        <button className="forensic-btn-primary">
                            Initialize Analysis
                        </button>
                    </div>
                </motion.div>
            </div>
        );
    }

    const isFake = analysis.prediction === 'FAKE';
    const confidence = Math.round(analysis.confidence * 100);

    return (
        <div className="space-y-6">
            {/* Result Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h2 className="text-2xl font-bold tracking-tight mb-1">{analysis.filename}</h2>
                    <div className="flex items-center gap-2 text-forensic-text-muted text-xs font-mono">
                        <Fingerprint className="w-3 h-3" />
                        <span>HASH: {analysis.image_hash}</span>
                    </div>
                </div>
                <button onClick={reset} className="forensic-btn-outline self-start">
                    New Workspace
                </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Visual Evidence Viewer */}
                <div className="lg:col-span-2 forensic-card overflow-hidden flex flex-col">
                    <div className="p-4 border-b border-forensic-border flex items-center justify-between bg-white/[0.02]">
                        <span className="text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Visual Evidence</span>
                        <div className="flex items-center gap-4">
                            <div className="flex items-center gap-2">
                                <span className="text-[10px] font-mono text-forensic-text-muted">Opacity</span>
                                <input
                                    type="range" min="0" max="1" step="0.1"
                                    value={opacity}
                                    onChange={(e) => setOpacity(parseFloat(e.target.value))}
                                    className="w-20 accent-forensic-accent"
                                    disabled={!showHeatmap}
                                />
                            </div>
                            <button
                                onClick={() => setShowHeatmap(!showHeatmap)}
                                className={`px-3 py-1 rounded-md text-[10px] font-mono transition-all ${showHeatmap ? 'bg-forensic-accent text-forensic-bg' : 'bg-white/5 text-forensic-text-secondary border border-white/10'}`}
                            >
                                {showHeatmap ? 'HEATMAP ACTIVE' : 'VIEW HEATMAP'}
                            </button>
                        </div>
                    </div>
                    <div className="relative flex-grow bg-black flex items-center justify-center min-h-[400px]">
                        <img
                            src={analysis.original_url}
                            alt="Forensic Artifact"
                            className="max-w-full max-h-[600px] object-contain"
                        />
                        {showHeatmap && (
                            <motion.img
                                initial={{ opacity: 0 }}
                                animate={{ opacity: opacity }}
                                src={analysis.heatmap_url}
                                alt="Forensic Heatmap"
                                className="absolute inset-0 w-full h-full object-contain"
                            />
                        )}
                        {!showHeatmap && (
                            <div className="absolute top-4 right-4 bg-black/60 backdrop-blur-md px-3 py-1 rounded text-[10px] font-mono text-white/50 border border-white/10">
                                ORIGINAL SOURCE
                            </div>
                        )}
                    </div>
                </div>

                {/* Verdict Card */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="forensic-card p-6 border-t-4" style={{ borderColor: isFake ? '#ef4444' : '#10b981' }}>
                        <p className="text-[10px] uppercase tracking-widest text-forensic-text-muted mb-2 font-mono">Integrity Verdict</p>
                        <div className={`text-5xl font-black mb-4 ${isFake ? 'text-forensic-danger' : 'text-forensic-success'}`}>
                            {analysis.prediction}
                        </div>
                        <div className="space-y-2">
                            <div className="flex justify-between text-xs font-mono">
                                <span className="text-forensic-text-muted">CONFIDENCE LEVEL</span>
                                <span className="text-forensic-accent">{confidence}%</span>
                            </div>
                            <div className="h-2 bg-forensic-bg rounded-full overflow-hidden border border-forensic-border">
                                <motion.div
                                    initial={{ width: 0 }}
                                    animate={{ width: `${confidence}%` }}
                                    transition={{ duration: 1, ease: "easeOut" }}
                                    className={`h-full ${isFake ? 'bg-forensic-danger' : 'bg-forensic-success'} shadow-glow`}
                                ></motion.div>
                            </div>
                        </div>
                    </div>

                    <div className="forensic-card p-6">
                        <div className="flex items-center gap-2 text-forensic-text-muted mb-4">
                            <FileText className="w-4 h-4" />
                            <span className="text-[10px] uppercase font-mono tracking-widest">Executive Summary</span>
                        </div>
                        <p className="text-sm leading-relaxed text-forensic-text-secondary italic">
                            "{analysis.conclusion}"
                        </p>
                    </div>
                </div>

                {/* Forensic Details */}
                <div className="lg:col-span-2 space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="forensic-card p-6">
                            <div className="flex items-center gap-2 text-forensic-text-muted mb-6">
                                <ShieldCheck className="w-4 h-4 text-forensic-accent" />
                                <span className="text-[10px] uppercase font-mono tracking-widest">Signal Anomalies</span>
                            </div>
                            <ul className="space-y-4">
                                {analysis.forensic_reasoning.contributing_factors.map((factor, i) => (
                                    <motion.li
                                        key={i}
                                        initial={{ opacity: 0, x: -10 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: i * 0.1 }}
                                        className="flex items-start gap-3 p-3 bg-white/5 rounded-lg border border-white/5 text-sm"
                                    >
                                        <div className="mt-1 w-1.5 h-1.5 rounded-full bg-forensic-accent shadow-glow"></div>
                                        <span className="text-forensic-text-secondary">{factor}</span>
                                    </motion.li>
                                ))}
                            </ul>
                        </div>

                        <div className="forensic-card p-6">
                            <div className="flex items-center gap-2 text-forensic-text-muted mb-6">
                                <Cpu className="w-4 h-4 text-forensic-accent" />
                                <span className="text-[10px] uppercase font-mono tracking-widest">Detection Weights</span>
                            </div>
                            <div className="h-[200px]">
                                <Bar
                                    data={{
                                        labels: Object.keys(analysis.forensic_reasoning.forensic_analysis).map(l => l.toUpperCase()),
                                        datasets: [{
                                            data: Object.values(analysis.forensic_reasoning.forensic_analysis).map(v => parseFloat(v.split(': ')[1])),
                                            backgroundColor: 'rgba(56, 189, 248, 0.5)',
                                            borderColor: '#38bdf8',
                                            borderWidth: 1,
                                            borderRadius: 4
                                        }]
                                    }}
                                    options={{
                                        indexAxis: 'y',
                                        responsive: true,
                                        maintainAspectRatio: false,
                                        plugins: { legend: { display: false } },
                                        scales: {
                                            x: { display: false },
                                            y: {
                                                ticks: { color: '#64748b', font: { size: 9, family: 'Space Mono' } },
                                                grid: { display: false }
                                            }
                                        }
                                    }}
                                />
                            </div>
                        </div>
                    </div>

                    <div className="forensic-card p-4 sm:p-6 bg-forensic-accent/5 border-forensic-accent/20 flex flex-col sm:flex-row items-center justify-between gap-4">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 bg-forensic-accent text-forensic-bg rounded-lg flex items-center justify-center">
                                <FileText className="w-6 h-6" />
                            </div>
                            <div>
                                <h4 className="font-bold text-forensic-text-primary">Forensic Certificate</h4>
                                <p className="text-xs text-forensic-text-muted font-mono uppercase tracking-tighter">AUTHENTICATED BY PROTOCOL v1.02</p>
                            </div>
                        </div>
                        <div className="flex gap-3 w-full sm:w-auto">
                            <button
                                onClick={() => showReport(analysis)}
                                className="forensic-btn-primary flex-grow sm:flex-grow-0 flex items-center justify-center gap-2"
                            >
                                Examine Report
                                <ChevronRight className="w-4 h-4" />
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
