import React from 'react';
import { motion } from 'framer-motion';
import { Cpu, Database, Award, Zap, Shield, BarChart3 } from 'lucide-react';

const ModelInfo = ({ data }) => {
    if (!data) return (
        <div className="flex items-center justify-center p-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-forensic-accent"></div>
        </div>
    );

    const stats = [
        { label: 'Core Algorithm', value: 'Random Forest Ensemble', icon: Cpu },
        { label: 'Accuracy Rating', value: '82.55%', icon: Award },
        { label: 'Active Sensors', value: '26 Signal Features', icon: Zap },
        { label: 'Explainability', value: 'Signal Influence Map', icon: Shield },
    ];

    return (
        <div className="space-y-8">
            <div>
                <h2 className="text-2xl font-bold tracking-tight mb-1">Engine Intelligence</h2>
                <p className="text-forensic-text-muted text-sm">System configuration and analysis model capabilities.</p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {stats.map((stat, i) => (
                    <motion.div
                        key={i}
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: i * 0.1 }}
                        className="forensic-card p-6"
                    >
                        <div className="p-3 bg-forensic-accent/10 rounded-xl w-fit mb-4">
                            <stat.icon className="text-forensic-accent w-5 h-5" />
                        </div>
                        <p className="text-[10px] text-forensic-text-muted font-mono uppercase tracking-widest mb-1">{stat.label}</p>
                        <p className="text-lg font-bold text-forensic-text-primary">{stat.value}</p>
                    </motion.div>
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Sensor Groups */}
                <div className="forensic-card p-8">
                    <div className="flex items-center gap-3 mb-8">
                        <BarChart3 className="text-forensic-accent w-6 h-6" />
                        <h3 className="text-xl font-bold">Forensic Signal Sensors</h3>
                    </div>
                    <div className="space-y-6">
                        <div className="group">
                            <div className="flex justify-between items-center mb-2">
                                <span className="text-sm font-medium text-forensic-text-secondary">Edges, Texture, Frequency, Intensity</span>
                                <span className="text-[10px] font-mono text-forensic-accent">PRIMARY_SENSOR_ARRAY</span>
                            </div>
                            <div className="h-1.5 bg-forensic-bg rounded-full overflow-hidden border border-forensic-border">
                                <motion.div
                                    initial={{ width: 0 }}
                                    animate={{ width: '100%' }}
                                    transition={{ delay: 0.5, duration: 1 }}
                                    className="h-full bg-gradient-to-r from-forensic-accent/20 to-forensic-accent shadow-glow"
                                ></motion.div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Dataset Description */}
                <div className="forensic-card p-8 relative overflow-hidden group">
                    <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 transition-opacity">
                        <Database className="w-48 h-48" />
                    </div>
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-6">
                            <Database className="text-forensic-accent w-6 h-6" />
                            <h3 className="text-xl font-bold">Training Configuration</h3>
                        </div>
                        <p className="text-forensic-text-secondary leading-relaxed mb-6">
                            This model was trained on a balanced dataset of 5,000+ high-resolution authentic and GAN-generated images. It utilizes classical forensic signal analysis to detect structural anomalies without the bias found in deep-learning-only approaches.
                        </p>
                        <div className="bg-white/5 border border-forensic-border rounded-xl p-6">
                            <div className="flex items-center justify-between font-mono text-xs">
                                <span className="text-forensic-text-muted">LAST RECALIBRATION</span>
                                <span className="text-forensic-text-secondary">{new Date(data.last_trained).toDateString()}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ModelInfo;
