import React, { useRef, useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Camera, RefreshCcw, ShieldCheck, Activity, Brain, AlertTriangle } from 'lucide-react';
import { analyzeRealtime } from '../api';

const LiveCamera = () => {
    const videoRef = useRef(null);
    const canvasRef = useRef(null);
    const [stream, setStream] = useState(null);
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const startCamera = async () => {
        try {
            const mediaStream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: 'user', width: 640, height: 480 }
            });
            if (videoRef.current) {
                videoRef.current.srcObject = mediaStream;
                setStream(mediaStream);
                setError(null);
            }
        } catch (err) {
            console.error("Camera access denied:", err);
            setError("Camera access denied. Please enable permissions.");
        }
    };

    const stopCamera = () => {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            setStream(null);
        }
    };

    useEffect(() => {
        return () => stopCamera();
    }, [stream]);

    // Periodic analysis
    useEffect(() => {
        let interval;
        if (stream && isAnalyzing) {
            interval = setInterval(captureAndAnalyze, 2000);
        }
        return () => clearInterval(interval);
    }, [stream, isAnalyzing]);

    const captureAndAnalyze = async () => {
        if (!videoRef.current || !canvasRef.current) return;

        const canvas = canvasRef.current;
        const video = videoRef.current;
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        const base64Frame = canvas.toDataURL('image/jpeg', 0.8);

        try {
            const data = await analyzeRealtime(base64Frame);
            if (data.success) {
                setResult(data);
            }
        } catch (err) {
            console.error("Realtime analysis error:", err);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-3xl font-bold text-forensic-text-primary">Live Forensic Stream</h2>
                    <p className="text-forensic-text-muted text-sm uppercase tracking-widest font-mono mt-1">Real-time signal analysis & anomaly detection</p>
                </div>
                <div className="flex gap-3">
                    {!stream ? (
                        <button
                            onClick={startCamera}
                            className="px-6 py-2.5 bg-forensic-accent text-forensic-bg rounded-xl font-bold flex items-center gap-2 hover:bg-forensic-accent/90 transition-all shadow-lg shadow-forensic-accent/20"
                        >
                            <Camera className="w-4 h-4" /> Initialize Camera
                        </button>
                    ) : (
                        <button
                            onClick={() => setIsAnalyzing(!isAnalyzing)}
                            className={`px-6 py-2.5 rounded-xl font-bold flex items-center gap-2 transition-all ${isAnalyzing ? 'bg-red-500 text-white shadow-lg shadow-red-500/20' : 'bg-forensic-accent text-forensic-bg shadow-lg shadow-forensic-accent/20'}`}
                        >
                            <Activity className={`w-4 h-4 ${isAnalyzing ? 'animate-pulse' : ''}`} />
                            {isAnalyzing ? 'Stop Analysis' : 'Start Real-time Analysis'}
                        </button>
                    )}
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
                {/* Main Feed */}
                <div className="lg:col-span-3 space-y-6">
                    <div className="relative aspect-video rounded-3xl bg-black flex items-center justify-center overflow-hidden border border-forensic-border shadow-2xl">
                        {!stream ? (
                            <div className="flex flex-col items-center gap-6 opacity-40">
                                <div className="w-20 h-20 bg-white/5 rounded-3xl flex items-center justify-center">
                                    <Camera className="w-10 h-10 text-forensic-text-muted" />
                                </div>
                                <div className="text-center">
                                    <p className="text-sm font-bold tracking-[0.2em] uppercase text-forensic-text-muted">Awaiting Source Connection</p>
                                    {error && <p className="text-red-500 text-xs mt-2">{error}</p>}
                                </div>
                            </div>
                        ) : (
                            <>
                                <video
                                    ref={videoRef}
                                    autoPlay
                                    playsInline
                                    muted
                                    className={`w-full h-full object-cover transition-opacity duration-500 ${result && isAnalyzing ? 'opacity-40' : 'opacity-100'}`}
                                />
                                <canvas ref={canvasRef} className="hidden" />

                                <AnimatePresence>
                                    {result && isAnalyzing && (
                                        <motion.img
                                            initial={{ opacity: 0 }}
                                            animate={{ opacity: 1 }}
                                            src={result.heatmap_overlay}
                                            className="absolute inset-0 w-full h-full object-cover z-10 pointer-events-none mix-blend-screen"
                                        />
                                    )}
                                </AnimatePresence>

                                <div className="absolute top-6 left-6 z-20 flex items-center gap-3 bg-black/40 backdrop-blur-md border border-white/10 px-4 py-1.5 rounded-full">
                                    <div className={`w-2 h-2 rounded-full ${isAnalyzing ? 'bg-red-500 animate-pulse' : 'bg-forensic-accent'}`} />
                                    <span className="text-[10px] font-mono font-bold text-white tracking-widest uppercase">
                                        {isAnalyzing ? 'Live Forensic Protocol Active' : 'Signal Preview Mode'}
                                    </span>
                                </div>

                                {isAnalyzing && (
                                    <motion.div
                                        animate={{ top: ['0%', '100%', '0%'] }}
                                        transition={{ duration: 3, repeat: Infinity, ease: "linear" }}
                                        className="absolute left-0 right-0 h-[1px] bg-forensic-accent/50 shadow-[0_0_15px_rgba(56,189,248,0.5)] z-20"
                                    />
                                )}
                            </>
                        )}
                    </div>
                </div>

                {/* Side Intelligence */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="bg-forensic-card border border-forensic-border rounded-2xl p-6 shadow-xl relative overflow-hidden">
                        <div className="absolute top-0 right-0 w-32 h-32 bg-forensic-accent/5 rounded-full -mr-16 -mt-16 blur-3xl" />

                        <h4 className="text-xs font-mono text-forensic-text-muted uppercase tracking-widest mb-6 flex items-center gap-2">
                            <Brain className="w-3 h-3 text-forensic-accent" /> Intelligence Output
                        </h4>

                        {!result ? (
                            <div className="py-12 text-center">
                                <Activity className="w-8 h-8 text-white/5 mx-auto mb-4" />
                                <p className="text-[10px] text-forensic-text-muted uppercase tracking-tighter">Waiting for analysis cycle...</p>
                            </div>
                        ) : (
                            <div className="space-y-6">
                                <div>
                                    <p className="text-xs text-forensic-text-muted font-mono mb-1 italic">Verdict</p>
                                    <div className={`text-3xl font-black ${result.verdict === 'FAKE' ? 'text-red-500' : 'text-emerald-500'}`}>
                                        {result.verdict}
                                    </div>
                                </div>

                                <div>
                                    <p className="text-xs text-forensic-text-muted font-mono mb-2 italic">Confidence Index</p>
                                    <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${result.confidence * 100}%` }}
                                            className={`h-full ${result.verdict === 'FAKE' ? 'bg-red-500' : 'bg-emerald-500'}`}
                                        />
                                    </div>
                                    <p className="text-right text-[10px] font-mono mt-1 text-forensic-text-secondary">{(result.confidence * 100).toFixed(1)}%</p>
                                </div>

                                <div className="pt-4 border-t border-white/5">
                                    <p className="text-xs text-forensic-text-muted font-mono mb-3 uppercase">Forensic Indicators</p>
                                    <div className="space-y-2">
                                        {result.forensic_reasoning.map((reason, idx) => (
                                            <div key={idx} className="flex gap-2 text-[11px] text-forensic-text-secondary bg-white/5 p-2 rounded border border-white/5">
                                                <AlertTriangle className="w-3 h-3 text-forensic-accent shrink-0 mt-0.5" />
                                                <span>{reason}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>

                    <div className="bg-forensic-card border border-forensic-border rounded-2xl p-6 text-center">
                        <ShieldCheck className={`w-12 h-12 mx-auto mb-4 transition-colors ${stream ? 'text-forensic-accent' : 'text-white/5'}`} />
                        <p className="text-[10px] text-forensic-text-muted mb-4 uppercase tracking-tighter">Encrypted Buffer Analysis Stream</p>
                        <button
                            onClick={stream ? stopCamera : startCamera}
                            className="w-full py-2.5 border border-forensic-border text-xs font-bold rounded-lg hover:bg-white/5 transition-colors flex items-center justify-center gap-2"
                        >
                            <RefreshCcw className="w-3 h-3" /> {stream ? 'Terminate Feed' : 'Initialize Feed'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default LiveCamera;
