"use client";
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowRight, Loader2 } from 'lucide-react';
import axios from 'axios';

export default function EvaluatePage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    domain: '',
    region: 'global',
    personal_data: false,
    human_oversight: true,
    bias_mitigation: true,
    explainability: true,
    data_sensitivity: 'low',
    description: ''
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value, type } = e.target as any;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? (e.target as HTMLInputElement).checked : value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
      const res = await axios.post(`${API_URL}/evaluate`, formData);
      console.log(res.data);

      const queryString = new URLSearchParams({
        score: res.data?.compliance_score?.toString() || '0',
        risk: res.data?.risk_level || 'Unknown',
        ethical_flags: JSON.stringify(res.data?.ethical_flags || []),
        recommendations: JSON.stringify(res.data?.recommendations || []),
        confidence: res.data?.confidence != null ? res.data.confidence.toString() : '',
        top_risk_factors: JSON.stringify(res.data?.top_risk_factors || []),
        model_type: res.data?.model_type || '',
        score_breakdown: JSON.stringify(res.data?.score_breakdown || {})
      }).toString();
      
      // Store bulky objects directly to avoid Next.js router URL string length truncation
      localStorage.setItem('app_input_summary', JSON.stringify(res.data?.input_summary || {}));

      
      router.push(`/results?${queryString}`);
    } catch (error) {
      console.error(error);
      alert("Evaluation failed. Please make sure the backend is running.");
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto animate-in fade-in py-8">
      <div className="space-y-4 mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Evaluate AI Application</h1>
        <p className="text-muted-foreground">Fill in the technical and ethical attributes of your AI system.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8 bg-zinc-900 border border-zinc-800 p-8 rounded-3xl shadow-lg">
        
        {/* Basic Info */}
        <section className="space-y-4">
          <h2 className="text-xl font-semibold border-b border-border/50 pb-2">Basic Information</h2>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <label className="text-sm font-medium">Application Name</label>
              <input required name="name" value={formData.name} onChange={handleChange} className="w-full rounded-xl border border-zinc-700 bg-zinc-800/50 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all" placeholder="e.g. HealthAssist AI" />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Domain</label>
              <input required name="domain" value={formData.domain} onChange={handleChange} className="w-full rounded-xl border border-zinc-700 bg-zinc-800/50 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all" placeholder="e.g. Healthcare, Finance" />
            </div>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Target Region</label>
            <select name="region" value={formData.region} onChange={handleChange} className="w-full rounded-xl border border-zinc-700 bg-zinc-800/50 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all">
              <option value="global">Global</option>
              <option value="eu">European Union (EU)</option>
              <option value="us">United States</option>
              <option value="asia">Asia Pacific</option>
            </select>
          </div>
        </section>

        {/* Ethical Attributes */}
        <section className="space-y-6">
          <h2 className="text-xl font-semibold border-b border-border/50 pb-2">Ethical & Data Attributes</h2>
          
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <label className="text-sm font-medium">Data Sensitivity</label>
              <select name="data_sensitivity" value={formData.data_sensitivity} onChange={handleChange} className="w-full rounded-xl border border-zinc-700 bg-zinc-800/50 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all">
                <option value="low">Low (Public Data)</option>
                <option value="medium">Medium (Internal Corporate Data)</option>
                <option value="high">High (PII, Health, Financial Data)</option>
              </select>
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <label className="flex items-start space-x-3 p-4 rounded-xl border border-zinc-800 bg-zinc-800/30 hover:bg-zinc-800 cursor-pointer transition-colors group">
              <input type="checkbox" name="personal_data" checked={formData.personal_data} onChange={handleChange} className="mt-1 w-4 h-4 rounded border-zinc-600 bg-zinc-700 text-primary focus:ring-primary" />
              <div>
                <span className="font-medium text-sm block group-hover:text-blue-400 transition-colors">Processes Personal Data</span>
                <span className="text-xs text-zinc-400 block mt-1">Check if the system handles user identifiable data.</span>
              </div>
            </label>
            
            <label className="flex items-start space-x-3 p-4 rounded-xl border border-zinc-800 bg-zinc-800/30 hover:bg-zinc-800 cursor-pointer transition-colors group">
              <input type="checkbox" name="human_oversight" checked={formData.human_oversight} onChange={handleChange} className="mt-1 w-4 h-4 rounded border-zinc-600 bg-zinc-700 text-primary focus:ring-primary" />
              <div>
                <span className="font-medium text-sm block group-hover:text-blue-400 transition-colors">Human Oversight</span>
                <span className="text-xs text-zinc-400 block mt-1">Check if a human is in the loop for critical decisions.</span>
              </div>
            </label>

            <label className="flex items-start space-x-3 p-4 rounded-xl border border-zinc-800 bg-zinc-800/30 hover:bg-zinc-800 cursor-pointer transition-colors group">
              <input type="checkbox" name="bias_mitigation" checked={formData.bias_mitigation} onChange={handleChange} className="mt-1 w-4 h-4 rounded border-zinc-600 bg-zinc-700 text-primary focus:ring-primary" />
              <div>
                <span className="font-medium text-sm block group-hover:text-blue-400 transition-colors">Bias Mitigation</span>
                <span className="text-xs text-zinc-400 block mt-1">System is actively monitored for fairness and bias.</span>
              </div>
            </label>

            <label className="flex items-start space-x-3 p-4 rounded-xl border border-zinc-800 bg-zinc-800/30 hover:bg-zinc-800 cursor-pointer transition-colors group">
              <input type="checkbox" name="explainability" checked={formData.explainability} onChange={handleChange} className="mt-1 w-4 h-4 rounded border-zinc-600 bg-zinc-700 text-primary focus:ring-primary" />
              <div>
                <span className="font-medium text-sm block group-hover:text-blue-400 transition-colors">Explainability</span>
                <span className="text-xs text-zinc-400 block mt-1">Model outputs can be interpreted and explained.</span>
              </div>
            </label>
          </div>
        </section>

        {/* Description */}
        <section className="space-y-4">
          <h2 className="text-xl font-semibold border-b border-border/50 pb-2">Detailed Description</h2>
          <div className="space-y-2">
            <textarea required name="description" value={formData.description} onChange={handleChange} rows={4} className="w-full rounded-xl border border-zinc-700 bg-zinc-800/50 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all block resize-none" placeholder="Briefly describe what this AI application does..." />
          </div>
        </section>

        <div className="pt-4 flex justify-end">
          <button 
            type="submit" 
            disabled={loading}
            className="inline-flex items-center justify-center rounded-full bg-blue-600 hover:bg-blue-500 px-8 py-3 text-sm font-medium text-white shadow-lg shadow-blue-500/20 transition-all focus:outline-none focus:ring-2 focus:ring-blue-500/50 hover:-translate-y-0.5 disabled:opacity-50 disabled:hover:translate-y-0"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : null}
            {!loading && <ArrowRight className="w-4 h-4 mr-2" />}
            Generate Compliance Report
          </button>
        </div>
      </form>
    </div>
  );
}
