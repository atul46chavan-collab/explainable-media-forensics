import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, Video, AlertCircle, CheckCircle2, Info, Eye, EyeOff, LayoutPanelTop } from 'lucide-react';
import { analyzeVideo } from '../api';

const VideoAnalyzer = ({ showReport }) => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [showHeatmaps, setShowHeatmaps] = useState(true);

    const handleFileChange = (e) => {
        const selected = e.target.files[0];
        if (selected && selected.type.startsWith('video/')) {
            setFile(selected);
            setResult(null);
        } else {
            alert('Please select a valid video file.');
        }
    };

    const handleAnalyze = async () => {
        if (!file) return;
        setLoading(true);
        try {
            const data = await analyzeVideo(file);
            setResult(data);
        } catch (err) {
            console.error(err);
            alert('Video analysis failed. Ensure server is running and file is valid.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-8">
            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <h2 className="text-3xl font-bold text-forensic-text-primary">Multi-Frame Forensic Suite</h2>
                    <p className="text-forensic-text-muted mt-1 uppercase tracking-wider text-xs font-mono">
                        Temporal Consistency & Frame-Level Authenticity Analysis
                    </p>
                </div>
                {result && (
                    <button
                        onClick={() => { setFile(null); setResult(null); }}
                        className="px-4 py-2 border border-forensic-border text-forensic-text-secondary hover:text-forensic-text-primary rounded-lg text-sm transition-colors"
                    >
                        New Analysis
                    </button>
                )}
            </div>

            {!result ? (
                <motion.div
                    initial={{ opacity: 0, scale: 0.98 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="grid grid-cols-1 lg:grid-cols-3 gap-8"
                >
                    {/* Upload Box */}
                    <div className="lg:col-span-2">
                        <label className={`relative group block w-full aspect-video rounded-3xl border-2 border-dashed transition-all cursor-pointer overflow-hidden ${file ? 'border-forensic-accent bg-forensic-accent/5' : 'border-forensic-border bg-forensic-card/50 hover:bg-forensic-card/80'} `}>
                            <input type="file" className="hidden" accept="video/*" onChange={handleFileChange} />

                            {file ? (
                                <div className="absolute inset-0 flex flex-col items-center justify-center p-12">
                                    <div className="w-16 h-16 bg-forensic-accent/20 rounded-2xl flex items-center justify-center mb-6">
                                        <Video className="text-forensic-accent w-8 h-8" />
                                    </div>
                                    <h3 className="text-xl font-bold text-forensic-text-primary text-center">{file.name}</h3>
                                    <p className="text-forensic-text-muted mt-2 font-mono text-sm">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>

                                    {!loading && (
                                        <button
                                            onClick={(e) => { e.preventDefault(); handleAnalyze(); }}
                                            className="mt-8 px-8 py-3 bg-forensic-accent text-forensic-bg rounded-xl font-bold hover:bg-forensic-accent/90 transition-all shadow-xl shadow-forensic-accent/20"
                                        >
                                            Initiate Deep Forensic Scan
                                        </button>
                                    )}
                                </div>
                            ) : (
                                <div className="absolute inset-0 flex flex-col items-center justify-center p-12">
                                    <div className="w-16 h-16 bg-white/5 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                                        <Upload className="text-forensic-text-muted w-8 h-8" />
                                    </div>
                                    <h3 className="text-xl font-bold text-forensic-text-primary">Upload Video Artifact</h3>
                                    <p className="text-forensic-text-muted mt-2 text-center max-w-sm">
                                        Drag and drop or click to upload video for temporal forensic evaluation. (MP4, MKV, AVI)
                                    </p>
                                </div>
                            )}

                            {loading && (
                                <div className="absolute inset-0 bg-forensic-bg/80 backdrop-blur-sm flex flex-col items-center justify-center z-10">
                                    <div className="w-64 h-2 bg-white/10 rounded-full overflow-hidden mb-6">
                                        <motion.div
                                            className="h-full bg-forensic-accent"
                                            animate={{ x: [-256, 256] }}
                                            transition={{ repeat: Infinity, duration: 1.5, ease: "linear" }}
                                        />
                                    </div>
                                    <p className="text-forensic-accent font-bold animate-pulse">EXTRACTING & ANALYZING FRAMES...</p>
                                    <p className="text-xs text-forensic-text-muted mt-2 font-mono">Running 26-Feature Forensic Ensemble per frame</p>
                                </div>
                            )}
                        </label>
                    </div>

                    {/* Guidelines */}
                    <div className="space-y-6">
                        <div className="bg-forensic-card border border-forensic-border rounded-2xl p-6">
                            <h4 className="font-bold text-forensic-text-primary flex items-center gap-2 mb-4">
                                <Info className="w-4 h-4 text-forensic-accent" />
                                Analysis Protocol
                            </h4>
                            <ul className="space-y-4 text-sm text-forensic-text-secondary">
                                <li className="flex gap-3">
                                    <span className="text-forensic-accent font-mono">01.</span>
                                    <span>Frames are extracted at 1-second intervals for computational efficiency.</span>
                                </li>
                                <li className="flex gap-3">
                                    <span className="text-forensic-accent font-mono">02.</span>
                                    <span>Each frame undergoes Signal Texture and Frequency analysis.</span>
                                </li>
                                <li className="flex gap-3">
                                    <span className="text-forensic-accent font-mono">03.</span>
                                    <span>Temporal consistency is checked across the video duration.</span>
                                </li>
                            </ul>
                        </div>
                    </div>
                </motion.div>
            ) : (
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="grid grid-cols-1 lg:grid-cols-4 gap-8"
                >
                    {/* Verdict Card */}
                    <div className="lg:col-span-1 space-y-6">
                        <div className={`p-8 rounded-3xl border-2 flex flex-col items-center text-center ${result.video_verdict === 'FAKE' ? 'border-red-500/50 bg-red-500/5' : 'border-emerald-500/50 bg-emerald-500/5'}`}>
                            <div className={`w-20 h-20 rounded-full flex items-center justify-center mb-6 ${result.video_verdict === 'FAKE' ? 'bg-red-500/20 text-red-500' : 'bg-emerald-500/20 text-emerald-500'}`}>
                                {result.video_verdict === 'FAKE' ? <AlertCircle className="w-10 h-10" /> : <CheckCircle2 className="w-10 h-10" />}
                            </div>
                            <h3 className="text-sm font-mono text-forensic-text-muted uppercase tracking-widest">Aggregate Verdict</h3>
                            <div className={`text-5xl font-black mt-2 ${result.video_verdict === 'FAKE' ? 'text-red-500' : 'text-emerald-500'}`}>
                                {result.video_verdict}
                            </div>
                            <div className="mt-4 px-4 py-1.5 bg-white/5 rounded-full text-xs font-bold text-forensic-text-secondary">
                                Confidence: {(result.confidence * 100).toFixed(2)}%
                            </div>
                        </div>

                        <div className="bg-forensic-card border border-forensic-border rounded-2xl p-6">
                            <h4 className="text-xs font-mono text-forensic-text-muted uppercase tracking-widest mb-4">Metadata Analysis</h4>
                            <div className="space-y-3">
                                <div className="flex justify-between text-sm">
                                    <span className="text-forensic-text-secondary">Duration</span>
                                    <span className="text-forensic-text-primary font-bold">{result.metadata.duration}s</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-forensic-text-secondary">Frames Analyzed</span>
                                    <span className="text-forensic-text-primary font-bold">{result.frames_analyzed}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-forensic-text-secondary">Avg. Frame Rate</span>
                                    <span className="text-forensic-text-primary font-bold">{result.metadata.fps} FPS</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Timeline & Details */}
                    <div className="lg:col-span-3 space-y-8">
                        {/* suspicious timestamps */}
                        <div className="bg-forensic-card border border-forensic-border rounded-3xl p-8">
                            <div className="flex items-center justify-between mb-8">
                                <h3 className="text-xl font-bold text-forensic-text-primary flex items-center gap-2">
                                    <Info className="w-5 h-5 text-forensic-accent" />
                                    Temporal Anomaly Timeline
                                </h3>
                                <div className="flex items-center gap-4">
                                    <button
                                        onClick={() => setShowHeatmaps(!showHeatmaps)}
                                        className="flex items-center gap-2 text-xs font-bold text-forensic-text-secondary hover:text-forensic-accent transition-colors"
                                    >
                                        {showHeatmaps ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                                        {showHeatmaps ? 'Hide Heatmaps' : 'Show Heatmaps'}
                                    </button>
                                </div>
                            </div>

                            {result.suspicious_timestamps.length > 0 ? (
                                <div className="relative h-24 mb-16 bg-white/5 rounded-xl border border-white/10 flex items-center">
                                    {/* Timeline track */}
                                    <div className="absolute top-1/2 left-0 right-0 h-0.5 bg-white/20 -translate-y-1/2 mx-8" />

                                    {/* Anomaly Markers */}
                                    {result.suspicious_timestamps.map((item, idx) => (
                                        <motion.div
                                            key={idx}
                                            initial={{ scale: 0 }}
                                            animate={{ scale: 1 }}
                                            transition={{ delay: idx * 0.05 }}
                                            style={{ left: `${(item.timestamp / result.metadata.duration) * 100}%` }}
                                            className="absolute top-1/2 -translate-y-1/2 group cursor-pointer"
                                        >
                                            <div className="w-4 h-4 bg-red-500 rounded-full shadow-[0_0_15px_rgba(239,68,68,0.5)] border-2 border-white ring-4 ring-transparent group-hover:ring-red-500/20 transition-all" />
                                            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 hidden group-hover:block bg-black text-white text-[10px] py-1 px-2 rounded whitespace-nowrap z-50">
                                                T: {item.timestamp}s | C: {(item.confidence * 100).toFixed(1)}%
                                            </div>
                                        </motion.div>
                                    ))}

                                    <div className="absolute bottom-2 left-8 text-[10px] text-forensic-text-muted font-mono">0.0s</div>
                                    <div className="absolute bottom-2 right-8 text-[10px] text-forensic-text-muted font-mono">{result.metadata.duration}s</div>
                                </div>
                            ) : (
                                <div className="py-12 text-center bg-white/5 rounded-2xl border border-white/5 mb-8">
                                    <p className="text-emerald-500 font-bold">NO TEMPORAL ANOMALIES DETECTED</p>
                                    <p className="text-xs text-forensic-text-muted mt-1">Artifact appears temporally consistent across all analyzed frames.</p>
                                </div>
                            )}

                            {/* Heatmap Previews */}
                            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                                {result.preview_heatmap_frames.map((frame, idx) => (
                                    <div key={idx} className="space-y-2">
                                        <div className="aspect-video bg-black rounded-lg overflow-hidden border border-forensic-border relative">
                                            {showHeatmaps ? (
                                                <img src={frame.heatmap_url} className="w-full h-full object-cover" alt="Heatmap" />
                                            ) : (
                                                <div className="w-full h-full flex items-center justify-center text-forensic-text-muted text-[10px]">
                                                    Heatmap {idx + 1}
                                                </div>
                                            )}
                                            <div className="absolute top-1 right-1 bg-black/60 px-1 rounded text-[8px] text-white">
                                                {frame.timestamp}s
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Full Report Toggle */}
                        <div className="bg-forensic-card border border-forensic-border rounded-3xl p-8 flex items-center justify-between">
                            <div>
                                <h4 className="text-lg font-bold text-forensic-text-primary">Official Forensic Report</h4>
                                <p className="text-sm text-forensic-text-muted mt-1">Generated ensemble analysis report with 26-marker explanation.</p>
                            </div>
                            <button
                                onClick={() => showReport(result)}
                                className="px-6 py-3 bg-forensic-accent text-forensic-bg rounded-xl font-bold flex items-center gap-2 hover:bg-forensic-accent/90 transition-all"
                            >
                                <LayoutPanelTop className="w-4 h-4" />
                                Review Full Report
                            </button>
                        </div>
                    </div>
                </motion.div>
            )}
        </div>
    );
};

export default VideoAnalyzer;
