"use client";
import { useSearchParams, useRouter } from 'next/navigation';
import { Suspense, useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, AlertTriangle, CheckCircle2, XOctagon, Info, Loader2 } from 'lucide-react';
import { ResponsiveContainer, RadialBarChart, RadialBar, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';

function ResultsContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  
  const score = parseInt(searchParams.get('score') || '0', 10);
  const risk = searchParams.get('risk') || 'Unknown';
  const flagsStr = searchParams.get('ethical_flags') || '[]';
  const recommendationsStr = searchParams.get('recommendations') || '[]';
  const confidenceStr = searchParams.get('confidence') || '';
  const confidence = confidenceStr ? parseFloat(confidenceStr) : null;
  const topRiskFactorsStr = searchParams.get('top_risk_factors') || '[]';
  const modelType = searchParams.get('model_type') || '';
  const scoreBreakdownStr = searchParams.get('score_breakdown') || '{}';
  
  const [inputSummary, setInputSummary] = useState<any>({});

  useEffect(() => {
    const savedSummary = localStorage.getItem('app_input_summary');
    if (savedSummary) {
      try {
        setInputSummary(JSON.parse(savedSummary));
      } catch (e) { }
    }
  }, []);

  let ethicalFlags: string[] = [];
  let recommendations: string[] = [];
  let topRiskFactors: any[] = [];
  let scoreBreakdown: Record<string, number> = {};
  try {
    ethicalFlags = JSON.parse(flagsStr);
    recommendations = JSON.parse(recommendationsStr);
    topRiskFactors = JSON.parse(topRiskFactorsStr);
    scoreBreakdown = JSON.parse(scoreBreakdownStr);
  } catch(e) {}

  const getRiskColor = (risk: string) => {
    switch (risk.toLowerCase()) {
      case 'minimal': return 'text-emerald-500 bg-emerald-500/10 border-emerald-500/20';
      case 'limited': return 'text-yellow-500 bg-yellow-500/10 border-yellow-500/20';
      case 'high': return 'text-orange-500 bg-orange-500/10 border-orange-500/20';
      case 'prohibited': return 'text-red-500 bg-red-500/10 border-red-500/20';
      default: return 'text-zinc-500 bg-zinc-500/10 border-zinc-500/20';
    }
  };

  const getRiskIcon = (risk: string) => {
    switch (risk.toLowerCase()) {
      case 'minimal': return <CheckCircle2 className="w-8 h-8 text-emerald-500" />;
      case 'limited': return <Info className="w-8 h-8 text-yellow-500" />;
      case 'high': return <AlertTriangle className="w-8 h-8 text-orange-500" />;
      case 'prohibited': return <XOctagon className="w-8 h-8 text-red-500" />;
      default: return null;
    }
  };

  const chartData = [{ name: 'Score', score: score, fill: score >= 80 ? '#10b981' : score >= 60 ? '#f59e0b' : score >= 40 ? '#f97316' : '#ef4444'}];

  return (
    <div className="max-w-5xl mx-auto py-8 animate-in fade-in zoom-in-95 duration-700">
      <button onClick={() => router.back()} className="inline-flex items-center text-sm text-zinc-400 hover:text-white mb-8 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-2" />
        Back to Evaluation
      </button>

      <div className="grid md:grid-cols-3 gap-8 mb-8">
        <div className="md:col-span-1 bg-zinc-900 border border-zinc-800 rounded-3xl p-8 flex flex-col items-center justify-center shadow-lg relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-purple-500/5" />
          <h3 className="text-zinc-400 font-medium mb-4 z-10">Compliance Score</h3>
          <div className="h-48 w-full z-10">
            <ResponsiveContainer width="100%" height="100%">
              <RadialBarChart 
                cx="50%" cy="50%" 
                innerRadius="70%" outerRadius="100%" 
                data={chartData} 
                startAngle={180} endAngle={0}
              >
                <RadialBar background={{ fill: '#27272a' }} dataKey="score" cornerRadius={10} />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/4 flex flex-col items-center">
            <span className="text-6xl font-black tracking-tighter">{score}</span>
            <span className="text-xs text-zinc-500 mt-1 uppercase font-bold tracking-widest">/ 100</span>
          </div>
        </div>

        <div className="md:col-span-2 space-y-6">
          <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg flex items-center space-x-6 relative overflow-hidden h-full">
            <div className={`p-6 rounded-3xl border ${getRiskColor(risk)} relative z-10`}>
              {getRiskIcon(risk)}
            </div>
            <div className="relative z-10">
              <h3 className="text-zinc-400 font-medium mb-1 uppercase tracking-wider text-sm">Assessed Risk Level</h3>
              <div className="text-4xl font-bold mb-2 capitalize tracking-tight">{risk} Risk</div>
              <p className="text-sm text-zinc-500 leading-relaxed max-w-lg">
                Based on a supervised thinking machine learning model combined with regulatory rule-based validation, this system falls into the <strong className="text-zinc-300">{risk.toLowerCase()}</strong> risk category according to global guidelines.
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg w-full mb-8">
        <h3 className="text-2xl font-semibold mb-6 pb-4 border-b border-zinc-800">Identified Ethical Flags</h3>
        {ethicalFlags.length === 0 ? (
          <div className="flex items-center space-x-4 text-emerald-500 bg-emerald-500/10 p-6 rounded-2xl border border-emerald-500/20">
            <CheckCircle2 className="w-8 h-8" />
            <div>
              <h4 className="font-semibold text-lg">Fully Compliant</h4>
              <p className="text-sm opacity-80 mt-1">No ethical flags detected based on the provided inputs.</p>
            </div>
          </div>
        ) : (
          <ul className="grid gap-4">
            {ethicalFlags.map((v, i) => (
              <li key={i} className="flex items-start space-x-4 text-red-400 bg-red-400/10 p-6 rounded-2xl border border-red-500/20 shadow-inner">
                <AlertTriangle className="w-6 h-6 shrink-0 mt-0.5 text-red-500" />
                <span className="text-base font-medium">{v}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      {recommendations.length > 0 && (
      <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg w-full mb-8">
        <h3 className="text-2xl font-semibold mb-6 pb-4 border-b border-zinc-800">Actionable Recommendations</h3>
        <ul className="grid gap-4">
          {recommendations.map((rec, i) => (
            <li key={i} className="flex items-start space-x-4 text-blue-400 bg-blue-400/10 p-6 rounded-2xl border border-blue-500/20 shadow-inner">
              <Info className="w-6 h-6 shrink-0 mt-0.5 text-blue-500" />
              <span className="text-base font-medium">{rec}</span>
            </li>
          ))}
        </ul>
      </div>
      )}

      {/* New AI System Summary Section */}
      <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg w-full mb-8">
        <h3 className="text-2xl font-semibold mb-6 pb-4 border-b border-zinc-800">AI System Summary</h3>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div className="space-y-1">
            <span className="text-sm text-zinc-500">Domain</span>
            <p className="font-medium capitalize">{inputSummary.domain ?? 'N/A'}</p>
          </div>
          <div className="space-y-1">
            <span className="text-sm text-zinc-500">Region</span>
            <p className="font-medium uppercase">{inputSummary.region ?? 'N/A'}</p>
          </div>
          <div className="space-y-1">
            <span className="text-sm text-zinc-500">Data Sensitivity</span>
            <p className="font-medium capitalize">{inputSummary.data_sensitivity ?? 'N/A'}</p>
          </div>
          
          <div className="space-y-1 pt-2">
            <span className="text-sm text-zinc-500 block">Processes Personal Data</span>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${inputSummary.processes_personal_data ? 'bg-blue-500/10 text-blue-400 border-blue-500/20' : 'bg-zinc-800 text-zinc-400 border-zinc-700'}`}>
              {inputSummary.processes_personal_data ? 'Yes' : 'No'}
            </span>
          </div>
          <div className="space-y-1 pt-2">
            <span className="text-sm text-zinc-500 block">Human Oversight</span>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${inputSummary.human_oversight ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
              {inputSummary.human_oversight ? 'Enabled' : 'Not Enabled'}
            </span>
          </div>
          <div className="space-y-1 pt-2">
            <span className="text-sm text-zinc-500 block">Bias Mitigation</span>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${inputSummary.bias_mitigation ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
              {inputSummary.bias_mitigation ? 'Enabled' : 'Not Enabled'}
            </span>
          </div>
          <div className="space-y-1 pt-2">
            <span className="text-sm text-zinc-500 block">Explainability</span>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${inputSummary.explainability ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/20'}`}>
              {inputSummary.explainability ? 'Enabled' : 'Not Enabled'}
            </span>
          </div>
        </div>
      </div>

      {/* Model Transparency Section */}
      {modelType && (
        <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg w-full mb-8">
          <div className="flex justify-between items-center mb-6 pb-4 border-b border-zinc-800">
            <h3 className="text-2xl font-semibold">Model Transparency</h3>
            <span className="text-sm border border-zinc-700 bg-zinc-800 px-3 py-1 rounded-full text-zinc-400 font-mono tracking-wider">
              {modelType}
            </span>
          </div>

          <div className="grid md:grid-cols-2 gap-8">
            <div className="bg-zinc-800/30 p-6 rounded-2xl border border-zinc-800 flex flex-col justify-center relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 rounded-full blur-2xl -mr-10 -mt-10 pointer-events-none" />
              <h4 className="text-zinc-400 font-medium mb-4">Prediction Confidence</h4>
              <div className="flex items-end space-x-4">
                <span className="text-6xl font-black text-white tracking-tighter">
                  {confidence !== null ? `${(confidence * 100).toFixed(2)}` : 'N/A'}
                  {confidence !== null && <span className="text-2xl text-zinc-500 font-bold">%</span>}
                </span>
              </div>
            </div>

            <div className="bg-zinc-800/30 p-6 rounded-2xl border border-zinc-800 flex flex-col justify-center">
              <h4 className="text-zinc-400 font-medium mb-4">Top 3 Risk Factors</h4>
              {topRiskFactors.length > 0 ? (
                <ul className="space-y-3">
                  {topRiskFactors.slice(0, 3).map((factor, idx) => (
                    <li key={idx} className="flex justify-between items-center text-sm p-3 rounded-lg border border-zinc-800/50 bg-zinc-900/50">
                      <span className="font-medium text-zinc-300">{factor.feature}</span>
                      <span className="text-zinc-500 font-mono">{(factor.importance * 100).toFixed(1)}% weight</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="h-24 flex items-center justify-center border border-dashed border-zinc-700 rounded-xl bg-zinc-900/50">
                  <p className="text-sm text-zinc-500 italic">No feature data available.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Compliance Score Breakdown */}
      <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 shadow-lg w-full mb-8">
        <h3 className="text-2xl font-semibold mb-6 pb-4 border-b border-zinc-800">Compliance Score Breakdown</h3>
        <div className="space-y-3 max-w-2xl">
          {Object.entries(scoreBreakdown).map(([key, val], idx) => (
            <div key={idx} className="flex justify-between items-center text-base p-4 rounded-xl border border-zinc-800/50 bg-zinc-800/20">
              <span className="font-medium text-zinc-300">{key}</span>
              <span className="text-emerald-400 font-bold tracking-tight bg-emerald-500/10 px-3 py-1 rounded-full border border-emerald-500/20">
                +{val}
              </span>
            </div>
          ))}
          <div className="flex justify-between items-center text-lg p-5 mt-4 rounded-xl border border-blue-500/20 bg-blue-500/10">
            <span className="font-semibold text-white">Total Dynamic Score</span>
            <span className="text-blue-400 font-black tracking-tighter">
              {score} / 100
            </span>
          </div>
        </div>
      </div>

      
      <div className="flex justify-center mt-12">
        <Link 
          href="/"
          className="inline-flex items-center justify-center rounded-full border border-zinc-700 bg-zinc-800/80 px-8 py-4 text-sm font-medium hover:bg-zinc-700 transition-all hover:-translate-y-1 shadow-md hover:shadow-xl group"
        >
          <ArrowLeft className="w-4 h-4 mr-2 group-hover:-translate-x-1 transition-transform" />
          Return to Dashboard
        </Link>
      </div>
    </div>
  );
}

export default function ResultsPage() {
  return (
    <Suspense fallback={<div className="flex justify-center py-24"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>}>
      <ResultsContent />
    </Suspense>
  );
}
