import Link from 'next/link';
import { ArrowRight, ShieldCheck, Scale, FileSearch } from 'lucide-react';

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center space-y-16 py-12 md:py-24 animate-in fade-in slide-in-from-bottom-4 duration-1000">
      <div className="text-center space-y-6 max-w-3xl">
        <div className="inline-flex items-center rounded-full border border-primary/20 bg-primary/10 px-3 py-1 text-sm text-primary mb-4">
          <span className="flex h-2 w-2 rounded-full bg-primary mr-2"></span>
          AI Act Ready
        </div>
        <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-blue-400 via-indigo-500 to-purple-600">
          Ethical Compliance Checker <br/> for AI Applications
        </h1>
        <p className="text-lg md:text-xl text-zinc-400 max-w-2xl mx-auto">
          Ensure your AI systems adhere to the highest standards of ethics, fairness, and transparency with our comprehensive multi-agent evaluation engine.
        </p>
        <div className="pt-4 flex flex-col sm:flex-row justify-center items-center gap-4">
          <Link 
            href="/evaluate" 
            className="inline-flex items-center justify-center rounded-full bg-primary px-8 py-3 text-sm font-medium text-white shadow transition-all hover:bg-primary/90 hover:scale-105"
          >
            Start Evaluation
            <ArrowRight className="ml-2 h-4 w-4" />
          </Link>
          <a
            href="https://artificialintelligenceact.eu/" 
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center justify-center rounded-full border border-border bg-background px-8 py-3 text-sm font-medium shadow-sm transition-all hover:bg-zinc-800"
          >
            Read the EU AI Act
          </a>
        </div>
      </div>
      
      <div className="grid md:grid-cols-3 gap-8 pt-12 border-t border-border/50 w-full">
        <div className="flex flex-col items-center text-center space-y-4 p-8 rounded-3xl bg-zinc-900 border border-zinc-800 shadow-sm transition-all hover:-translate-y-1 hover:border-blue-500/50">
          <div className="p-4 bg-blue-500/10 rounded-2xl">
            <ShieldCheck className="w-8 h-8 text-blue-500" />
          </div>
          <h3 className="text-xl font-semibold">Security & Privacy</h3>
          <p className="text-sm text-zinc-400">Rigorous checks against personal data mishandling and ensuring data sensitivity boundaries.</p>
        </div>
        
        <div className="flex flex-col items-center text-center space-y-4 p-8 rounded-3xl bg-zinc-900 border border-zinc-800 shadow-sm transition-all hover:-translate-y-1 hover:border-purple-500/50">
          <div className="p-4 bg-purple-500/10 rounded-2xl">
            <Scale className="w-8 h-8 text-purple-500" />
          </div>
          <h3 className="text-xl font-semibold">OECD Fairness</h3>
          <p className="text-sm text-zinc-400">Evaluating models to mitigate bias, prevent discrimination, and maintain human oversight.</p>
        </div>
        
        <div className="flex flex-col items-center text-center space-y-4 p-8 rounded-3xl bg-zinc-900 border border-zinc-800 shadow-sm transition-all hover:-translate-y-1 hover:border-indigo-500/50">
          <div className="p-4 bg-indigo-500/10 rounded-2xl">
            <FileSearch className="w-8 h-8 text-indigo-500" />
          </div>
          <h3 className="text-xl font-semibold">Transparency</h3>
          <p className="text-sm text-zinc-400">Assessing the explainability of the AI decision-making processes to stakeholders.</p>
        </div>
      </div>

      <div className="pt-16 w-full max-w-5xl text-center space-y-8 pb-8">
        <h2 className="text-2xl md:text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-zinc-200 to-zinc-500 tracking-tight">
          International AI Ethics Frameworks Referenced
        </h2>
        <div className="flex flex-wrap justify-center gap-4">
          <a href="https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai" target="_blank" rel="noreferrer" className="px-6 py-3 rounded-xl bg-zinc-900 border border-zinc-800 hover:border-blue-500/50 hover:bg-zinc-800/80 transition-all text-sm font-medium text-zinc-300 hover:text-white shadow-sm">
            EU AI Act (European Commission)
          </a>
          <a href="https://oecd.ai/en/ai-principles" target="_blank" rel="noreferrer" className="px-6 py-3 rounded-xl bg-zinc-900 border border-zinc-800 hover:border-purple-500/50 hover:bg-zinc-800/80 transition-all text-sm font-medium text-zinc-300 hover:text-white shadow-sm">
            OECD AI Principles
          </a>
          <a href="https://www.unesco.org/en/artificial-intelligence/recommendation-ethics" target="_blank" rel="noreferrer" className="px-6 py-3 rounded-xl bg-zinc-900 border border-zinc-800 hover:border-indigo-500/50 hover:bg-zinc-800/80 transition-all text-sm font-medium text-zinc-300 hover:text-white shadow-sm">
            UNESCO AI Ethics Recommendation
          </a>
          <a href="https://www.nist.gov/itl/ai-risk-management-framework" target="_blank" rel="noreferrer" className="px-6 py-3 rounded-xl bg-zinc-900 border border-zinc-800 hover:border-teal-500/50 hover:bg-zinc-800/80 transition-all text-sm font-medium text-zinc-300 hover:text-white shadow-sm">
            NIST AI Risk Management Framework
          </a>
          <a href="https://ethicsinaction.ieee.org/" target="_blank" rel="noreferrer" className="px-6 py-3 rounded-xl bg-zinc-900 border border-zinc-800 hover:border-rose-500/50 hover:bg-zinc-800/80 transition-all text-sm font-medium text-zinc-300 hover:text-white shadow-sm">
            IEEE Ethically Aligned Design
          </a>
        </div>
      </div>
    </div>
  );
}
