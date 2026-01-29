import React from 'react';
import { motion } from 'framer-motion';
import { Clock, Download, ExternalLink, Filter, Search } from 'lucide-react';

const History = ({ data, showReport }) => {
    return (
        <div className="space-y-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h2 className="text-2xl font-bold tracking-tight mb-1">Audit Log</h2>
                    <p className="text-forensic-text-muted text-sm">Historical archive of all analyzed forensic signal artifacts.</p>
                </div>

                <div className="flex items-center gap-3">
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-forensic-text-muted" />
                        <input
                            type="text"
                            placeholder="Search artifacts..."
                            className="forensic-input pl-10 text-sm w-full md:w-64"
                        />
                    </div>
                    <button className="forensic-btn-outline px-3 py-2">
                        <Filter className="w-4 h-4" />
                    </button>
                </div>
            </div>

            <div className="forensic-card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="bg-white/[0.02] border-b border-forensic-border">
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Filename</th>
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Type</th>
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Verdict</th>
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Confidence</th>
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted">Timestamp</th>
                                <th className="px-6 py-4 text-[10px] uppercase font-mono tracking-widest text-forensic-text-muted text-right">Action</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-forensic-border/30">
                            {data.length === 0 ? (
                                <tr>
                                    <td colSpan="5" className="px-6 py-12 text-center text-forensic-text-muted italic">
                                        <div className="flex flex-col items-center gap-2">
                                            <Clock className="w-8 h-8 opacity-20" />
                                            <span>No analysis history recorded in this session.</span>
                                        </div>
                                    </td>
                                </tr>
                            ) : (
                                data.map((item, i) => (
                                    <motion.tr
                                        key={i}
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        transition={{ delay: i * 0.05 }}
                                        className="hover:bg-white/[0.01] transition-colors group"
                                    >
                                        <td className="px-6 py-4 font-medium text-forensic-text-primary whitespace-nowrap">{item.filename}</td>
                                        <td className="px-6 py-4 uppercase text-[10px] font-mono text-forensic-text-muted">{item.media_type || 'image'}</td>
                                        <td className="px-6 py-4">
                                            <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold tracking-wider ${item.prediction === 'FAKE'
                                                ? 'bg-forensic-danger/10 text-forensic-danger border border-forensic-danger/20'
                                                : 'bg-forensic-success/10 text-forensic-success border border-forensic-success/20'
                                                }`}>
                                                {item.prediction}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 text-sm font-mono text-forensic-text-secondary">
                                            {Math.round(item.confidence * 100)}%
                                        </td>
                                        <td className="px-6 py-4 text-sm text-forensic-text-muted whitespace-nowrap">
                                            {new Date(item.timestamp).toLocaleString()}
                                        </td>
                                        <td className="px-6 py-4 text-right">
                                            <div className="flex justify-end gap-2">
                                                <button
                                                    onClick={() => showReport(item)}
                                                    className="p-2 bg-forensic-accent/10 text-forensic-accent rounded-lg border border-forensic-accent/20 hover:bg-forensic-accent hover:text-forensic-bg transition-all"
                                                    title="View Full Evidence"
                                                >
                                                    <ExternalLink className="w-4 h-4" />
                                                </button>
                                            </div>
                                        </td>
                                    </motion.tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default History;
