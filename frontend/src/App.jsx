import React, { useState, useEffect } from 'react';
import { analyzeImage, fetchHistory, fetchModelInfo } from './api';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import History from './components/History';
import ModelInfo from './components/ModelInfo';
import LiveCamera from './components/LiveCamera';
import VideoAnalyzer from './components/VideoAnalyzer';
import { motion, AnimatePresence } from 'framer-motion';

import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  Tooltip, Legend
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

const App = () => {
  const [section, setSection] = useState('dashboard');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [model, setModel] = useState(null);
  const [selectedReport, setSelectedReport] = useState(null);

  const reset = () => {
    setAnalysis(null);
    setSection('dashboard');
  };

  useEffect(() => {
    if (section === 'history') loadHistory();
    if (section === 'model') loadModel();
  }, [section]);

  const loadHistory = async () => {
    try {
      const data = await fetchHistory();
      setHistory(data);
    } catch (err) {
      console.error("Failed to load history:", err);
    }
  };

  const loadModel = async () => {
    try {
      const data = await fetchModelInfo();
      setModel(data);
    } catch (err) {
      console.error("Failed to load model info:", err);
    }
  };

  const onUpload = async (e) => {
    const file = e.target.files?.[0] || e.dataTransfer?.files?.[0];
    if (!file) return;

    setLoading(true);
    setAnalysis(null);

    try {
      const res = await analyzeImage(file);
      setAnalysis(res);
      // Refresh history if we just did an analysis
      loadHistory();
    } catch (err) {
      alert("Analysis engine offline or artifact unreadable.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = (report) => {
    const element = document.createElement("a");
    const file = new Blob([report.report_text], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = `Forensic_Report_${report.filename}.txt`;
    document.body.appendChild(element);
    element.click();
  };

  return (
    <Layout activeSection={section} onSectionChange={setSection}>
      <AnimatePresence mode="wait">
        {section === 'dashboard' && (
          <Dashboard
            key="dashboard"
            analysis={analysis}
            onUpload={onUpload}
            reset={reset}
            showReport={(data) => setSelectedReport(data)}
            loading={loading}
          />
        )}
        {section === 'video' && (
          <VideoAnalyzer
            key="video"
            showReport={(data) => setSelectedReport(data)}
          />
        )}
        {section === 'history' && (
          <History
            key="history"
            data={history}
            showReport={(data) => setSelectedReport(data)}
          />
        )}
        {section === 'model' && (
          <ModelInfo
            key="model"
            data={model}
          />
        )}
        {section === 'live' && (
          <LiveCamera key="live" />
        )}
      </AnimatePresence>

      {/* Global Modal for Reports */}
      <AnimatePresence>
        {selectedReport && (
          <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 sm:p-10">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 bg-black/95 backdrop-blur-md"
              onClick={() => setSelectedReport(null)}
            />
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 20 }}
              className="relative w-full max-w-6xl max-h-full bg-forensic-card border border-forensic-border rounded-2xl shadow-2xl overflow-hidden flex flex-col"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-center justify-between px-6 py-4 border-b border-forensic-border bg-white/5">
                <div>
                  <h3 className="text-lg font-bold text-forensic-text-primary">Forensic Evidence Archive</h3>
                  <p className="text-xs text-forensic-text-muted font-mono">{selectedReport.filename} {selectedReport.image_hash ? `// ${selectedReport.image_hash}` : `// ${selectedReport.media_type}`}</p>
                </div>
                <button
                  onClick={() => setSelectedReport(null)}
                  className="p-2 hover:bg-white/10 rounded-full transition-colors text-forensic-text-muted"
                >
                  <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              <div className="flex-grow overflow-y-auto grid grid-cols-1 lg:grid-cols-2 gap-0">
                {/* Heatmap/Visual side */}
                <div className="bg-black flex items-center justify-center p-8 border-r border-forensic-border">
                  <div className="relative group w-full h-full flex items-center justify-center">
                    {selectedReport.media_type === 'video' ? (
                      <video
                        src={selectedReport.original_url}
                        controls
                        className="max-w-full max-h-[500px]"
                      />
                    ) : (
                      <>
                        <img
                          src={selectedReport.original_url}
                          className="max-w-full max-h-[500px] object-contain opacity-40"
                          alt="Original"
                        />
                        <img
                          src={selectedReport.heatmap_url}
                          className="absolute max-w-full max-h-[500px] object-contain"
                          alt="Heatmap"
                        />
                      </>
                    )}
                    <div className="absolute bottom-4 left-4 bg-black/60 px-3 py-1 rounded text-[10px] font-mono text-forensic-accent border border-forensic-accent/20">
                      {selectedReport.media_type === 'video' ? 'VIDEO SOURCE ANALYSIS' : 'SIGNAL ANOMALY MAP OVERLAY'}
                    </div>
                  </div>
                </div>

                {/* Report Content side */}
                <div className="p-8 bg-white overflow-y-auto">
                  <style>{`
                      .forensic-report-content { color: #1a1a1a; font-family: 'Inter', sans-serif; }
                      .forensic-report-content h1, .forensic-report-content h2 { color: #000; border-bottom: 2px solid #eee; padding-bottom: 10px; margin-bottom: 20px; }
                      .forensic-report-content table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                      .forensic-report-content th, .forensic-report-content td { padding: 12px; border-bottom: 1px solid #eee; text-align: left; }
                      .forensic-report-content .key-finding { background: #f8f9fa; padding: 15px; border-left: 4px solid #38bdf8; margin: 10px 0; }
                   `}</style>
                  <div
                    className="forensic-report-content"
                    dangerouslySetInnerHTML={{ __html: selectedReport.html_report }}
                  />
                </div>
              </div>

              <div className="px-6 py-4 bg-forensic-bg/50 border-t border-forensic-border flex justify-end gap-4">
                <button
                  onClick={() => downloadReport(selectedReport)}
                  className="px-4 py-2 border border-forensic-border text-forensic-text-secondary rounded-lg text-sm font-bold hover:text-forensic-text-primary hover:bg-white/5 transition-colors"
                >
                  Download Summary (TXT)
                </button>
                <button
                  onClick={() => window.print()}
                  className="px-4 py-2 bg-forensic-accent text-forensic-bg rounded-lg text-sm font-bold hover:bg-forensic-accent/90 transition-colors"
                >
                  Print Full Certificate
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </Layout>
  );
};

export default App;
