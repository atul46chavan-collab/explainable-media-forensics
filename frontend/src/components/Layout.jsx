import React from 'react';
import { motion } from 'framer-motion';
import { Activity, LayoutDashboard, History as HistoryIcon, Info, Camera } from 'lucide-react';

const Layout = ({ children, activeSection, onSectionChange }) => {
    const navItems = [
        { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
        { id: 'video', label: 'Video Analysis', icon: Activity },
        { id: 'live', label: 'Live Stream', icon: Camera },
        { id: 'history', label: 'Audit Log', icon: HistoryIcon },
        { id: 'model', label: 'Engine', icon: Info },
    ];

    return (
        <div className="min-h-screen bg-forensic-bg flex flex-col">
            {/* Navigation Header */}
            <header className="sticky top-0 z-50 glass border-b border-forensic-border px-6 py-4">
                <div className="max-w-7xl mx-auto flex items-center justify-between">
                    <motion.div
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="flex items-center gap-3"
                    >
                        <div className="p-2 bg-forensic-accent/10 rounded-lg">
                            <Activity className="text-forensic-accent w-6 h-6" />
                        </div>
                        <div>
                            <h1 className="text-xl font-bold tracking-tight text-forensic-text-primary">
                                Forensic<span className="text-forensic-accent">Eye</span>
                            </h1>
                            <p className="text-[10px] uppercase tracking-[0.2em] text-forensic-text-muted font-mono leading-none">
                                Signal Authenticity Protocol
                            </p>
                        </div>
                    </motion.div>

                    <nav className="hidden md:flex items-center gap-1">
                        {navItems.map((item) => (
                            <button
                                key={item.id}
                                onClick={() => onSectionChange(item.id)}
                                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${activeSection === item.id
                                    ? 'bg-forensic-accent/10 text-forensic-accent ring-1 ring-forensic-accent/30'
                                    : 'text-forensic-text-secondary hover:text-forensic-text-primary hover:bg-white/5'
                                    }`}
                            >
                                <item.icon className="w-4 h-4" />
                                <span className="text-sm font-medium">{item.label}</span>
                            </button>
                        ))}
                    </nav>
                </div>
            </header>

            {/* Main Content */}
            <main className="flex-grow max-w-7xl mx-auto w-full px-6 py-8">
                <motion.div
                    key={activeSection}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.3 }}
                >
                    {children}
                </motion.div>
            </main>

            {/* Footer */}
            <footer className="border-t border-forensic-border py-8 px-6 bg-forensic-card/50">
                <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-center gap-4">
                    <p className="text-sm text-forensic-text-muted font-mono">
                        SECURED BY FORENSIC-EYE v1.02 // DISTRIBUTED ARCHITECTURE
                    </p>
                    <div className="flex gap-6">
                        <a href="#" className="text-xs text-forensic-text-muted hover:text-forensic-accent transition-colors">Documentation</a>
                        <a href="#" className="text-xs text-forensic-text-muted hover:text-forensic-accent transition-colors">API Access</a>
                        <a href="#" className="text-xs text-forensic-text-muted hover:text-forensic-accent transition-colors">System Status</a>
                    </div>
                </div>
            </footer>

            {/* Mobile Nav */}
            <div className="md:hidden fixed bottom-6 left-1/2 -translate-x-1/2 glass border border-forensic-border rounded-2xl px-4 py-2 flex gap-1 shadow-2xl z-50">
                {navItems.map((item) => (
                    <button
                        key={item.id}
                        onClick={() => onSectionChange(item.id)}
                        className={`p-3 rounded-xl transition-all ${activeSection === item.id
                            ? 'bg-forensic-accent text-forensic-bg'
                            : 'text-forensic-text-secondary'
                            }`}
                    >
                        <item.icon className="w-5 h-5" />
                    </button>
                ))}
            </div>
        </div>
    );
};

export default Layout;
