'use client';

import React from 'react';
import Link from 'next/link';
import {
  FileText,
  MessageSquare,
  Zap,
  Shield,
  ArrowRight,
  CheckCircle,
} from 'lucide-react';

const features = [
  {
    icon: FileText,
    title: 'PDF Intelligence',
    description: 'Upload and analyze multiple PDF documents instantly',
  },
  {
    icon: MessageSquare,
    title: 'Natural Conversation',
    description: 'Ask questions in natural language and get precise answers',
  },
  {
    icon: Zap,
    title: 'Lightning Fast',
    description: 'Semantic search powered by advanced AI embeddings',
  },
  {
    icon: Shield,
    title: 'Source Cited',
    description: 'Every answer includes citations with page numbers',
  },
];

const benefits = [
  'Multi-document retrieval and analysis',
  'Page-level citations for complete transparency',
  'Document summaries generated automatically',
  'Search across all uploaded files',
  'Beautiful dark mode support',
  'Production-ready architecture',
];

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-800">
      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-700">
        <div className="container flex items-center justify-between h-16">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-primary-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">VM</span>
            </div>
            <span className="font-bold text-xl text-slate-900 dark:text-white">VectraMind</span>
          </div>

          <div className="flex items-center gap-4">
            <Link href="/dashboard">
              <button className="btn-ghost">Dashboard</button>
            </Link>
            <Link href="/dashboard">
              <button className="btn-primary">Get Started</button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4">
        <div className="container max-w-4xl mx-auto text-center">
          <div className="inline-block mb-6 px-4 py-2 bg-primary-100 dark:bg-primary-900 rounded-full">
            <span className="text-primary-700 dark:text-primary-200 text-sm font-semibold">
              AI-Powered Document Intelligence
            </span>
          </div>

          <h1 className="text-5xl md:text-6xl font-bold text-slate-900 dark:text-white mb-6 leading-tight">
            Chat with Your PDFs, Powered by AI
          </h1>

          <p className="text-xl text-slate-600 dark:text-slate-300 mb-8 leading-relaxed max-w-2xl mx-auto">
            Upload PDF documents and ask questions in natural language. Get accurate, source-cited answers powered by advanced AI and semantic search.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
            <Link href="/dashboard">
              <button className="btn-primary px-8 py-3 text-lg">
                Start for Free <ArrowRight className="w-5 h-5 ml-2 inline" />
              </button>
            </Link>
            <button className="btn-secondary px-8 py-3 text-lg">
              View Demo
            </button>
          </div>

          {/* Features Grid */}
          <div className="grid md:grid-cols-2 gap-6 max-w-3xl mx-auto mb-20">
            {features.map((feature, idx) => (
              <div
                key={idx}
                className="card-elevated p-6 text-left hover:border-primary-300 dark:hover:border-primary-500 transition-colors"
              >
                <feature.icon className="w-8 h-8 text-primary-600 dark:text-primary-400 mb-3" />
                <h3 className="font-bold text-lg text-slate-900 dark:text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-slate-600 dark:text-slate-400">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="py-20 px-4 bg-white dark:bg-slate-800 border-t border-slate-200 dark:border-slate-700">
        <div className="container max-w-3xl mx-auto">
          <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-12 text-center">
            Why VectraMind?
          </h2>

          <div className="grid gap-4">
            {benefits.map((benefit, idx) => (
              <div key={idx} className="flex items-start gap-3">
                <CheckCircle className="w-6 h-6 text-primary-600 dark:text-primary-400 flex-shrink-0 mt-0.5" />
                <span className="text-lg text-slate-700 dark:text-slate-300">{benefit}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4">
        <div className="container max-w-2xl mx-auto bg-gradient-to-r from-primary-600 to-primary-700 rounded-2xl p-12 text-center text-white">
          <h2 className="text-3xl font-bold mb-4">
            Ready to Transform Your Document Analysis?
          </h2>
          <p className="text-primary-100 mb-8">
            Start using VectraMind today. No credit card required.
          </p>
          <Link href="/dashboard">
            <button className="bg-white text-primary-600 px-8 py-3 rounded-lg font-bold hover:bg-slate-50 transition-colors">
              Launch Dashboard
            </button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 dark:border-slate-700 py-8 px-4 bg-white dark:bg-slate-800">
        <div className="container flex flex-col md:flex-row items-center justify-between">
          <div className="flex items-center gap-2 mb-4 md:mb-0">
            <div className="w-6 h-6 bg-gradient-to-br from-primary-500 to-primary-600 rounded flex items-center justify-center">
              <span className="text-white font-bold text-xs">VM</span>
            </div>
            <span className="font-semibold text-slate-900 dark:text-white">VectraMind</span>
          </div>

          <p className="text-slate-600 dark:text-slate-400 text-sm">
            © 2024 VectraMind. Built with advanced AI for document intelligence.
          </p>
        </div>
      </footer>
    </div>
  );
}
