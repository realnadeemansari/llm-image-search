import React, { useState } from 'react';
import { Search, Image, Zap, Database, Server, Cloud, Cpu, Network } from 'lucide-react';

const ArchitectureDiagram = () => {
  const [selectedComponent, setSelectedComponent] = useState(null);

  const components = [
    {
      id: 'frontend',
      name: 'Web Interface',
      icon: Search,
      color: 'bg-blue-500',
      description: 'React-based UI for query input and result display',
      tech: ['React', 'TailwindCSS', 'Axios']
    },
    {
      id: 'api',
      name: 'FastAPI Backend',
      icon: Server,
      color: 'bg-green-500',
      description: 'RESTful API with async endpoints',
      tech: ['FastAPI', 'Uvicorn', 'Pydantic']
    },
    {
      id: 'embedding',
      name: 'Embedding Engine',
      icon: Cpu,
      color: 'bg-purple-500',
      description: 'CLIP model for vision-language embeddings',
      tech: ['OpenAI CLIP', 'PyTorch', 'Transformers']
    },
    {
      id: 'vector',
      name: 'Vector Database',
      icon: Database,
      color: 'bg-yellow-500',
      description: 'FAISS for efficient similarity search',
      tech: ['FAISS', 'NumPy', 'Pickle']
    },
    {
      id: 'llm',
      name: 'Explanation Engine',
      icon: Zap,
      color: 'bg-red-500',
      description: 'LLM for generating search explanations',
      tech: ['GPT-4/Gemini', 'Vision API', 'Prompt Engineering']
    },
    {
      id: 'docker',
      name: 'Container Platform',
      icon: Cloud,
      color: 'bg-indigo-500',
      description: 'Dockerized deployment',
      tech: ['Docker', 'Docker Compose', 'NGINX']
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">
            Enterprise Visual Search System
          </h1>
          <p className="text-xl text-purple-200">
            AI-Powered Image Search with Semantic Understanding
          </p>
        </div>

        {/* Architecture Flow */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
          {components.map((component) => {
            const Icon = component.icon;
            return (
              <div
                key={component.id}
                onClick={() => setSelectedComponent(component)}
                className={`${component.color} p-6 rounded-xl shadow-2xl cursor-pointer transform transition-all hover:scale-105 hover:shadow-purple-500/50`}
              >
                <div className="flex items-center mb-4">
                  <Icon className="w-8 h-8 text-white mr-3" />
                  <h3 className="text-xl font-bold text-white">{component.name}</h3>
                </div>
                <p className="text-white text-sm opacity-90">{component.description}</p>
              </div>
            );
          })}
        </div>

        {/* Selected Component Details */}
        {selectedComponent && (
          <div className="bg-slate-800 rounded-xl p-8 shadow-2xl mb-12 animate-fade-in">
            <div className="flex items-center mb-6">
              {React.createElement(selectedComponent.icon, { className: "w-10 h-10 text-purple-400 mr-4" })}
              <h2 className="text-3xl font-bold text-white">{selectedComponent.name}</h2>
            </div>
            <p className="text-gray-300 text-lg mb-6">{selectedComponent.description}</p>
            <div className="flex flex-wrap gap-3">
              {selectedComponent.tech.map((tech, idx) => (
                <span
                  key={idx}
                  className="px-4 py-2 bg-purple-600 text-white rounded-full text-sm font-semibold"
                >
                  {tech}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* System Flow */}
        <div className="bg-slate-800 rounded-xl p-8 shadow-2xl">
          <h2 className="text-3xl font-bold text-white mb-6 flex items-center">
            <Network className="w-8 h-8 mr-3 text-purple-400" />
            System Workflow
          </h2>
          <div className="space-y-4">
            {[
              { step: 1, title: 'Image Preprocessing', desc: 'Download & generate CLIP embeddings for 25K images' },
              { step: 2, title: 'Index Creation', desc: 'Store embeddings in FAISS for O(log n) similarity search' },
              { step: 3, title: 'Query Processing', desc: 'Convert text query to embedding using CLIP text encoder' },
              { step: 4, title: 'Similarity Search', desc: 'Retrieve top-5 matches using cosine similarity' },
              { step: 5, title: 'Explanation Generation', desc: 'Use vision-language model to explain relevance' },
              { step: 6, title: 'Result Presentation', desc: 'Display images with AI-generated explanations' }
            ].map((item) => (
              <div key={item.step} className="flex items-start space-x-4 p-4 bg-slate-700 rounded-lg hover:bg-slate-600 transition-colors">
                <div className="flex-shrink-0 w-10 h-10 bg-purple-600 rounded-full flex items-center justify-center text-white font-bold">
                  {item.step}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white">{item.title}</h3>
                  <p className="text-gray-300 text-sm">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Key Features */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-gradient-to-br from-blue-600 to-blue-800 p-6 rounded-xl shadow-xl">
            <h3 className="text-xl font-bold text-white mb-3">⚡ Fast Search</h3>
            <p className="text-blue-100 text-sm">Sub-3 second latency with FAISS indexing</p>
          </div>
          <div className="bg-gradient-to-br from-green-600 to-green-800 p-6 rounded-xl shadow-xl">
            <h3 className="text-xl font-bold text-white mb-3">🎯 High Accuracy</h3>
            <p className="text-green-100 text-sm">CLIP-based semantic understanding</p>
          </div>
          <div className="bg-gradient-to-br from-purple-600 to-purple-800 p-6 rounded-xl shadow-xl">
            <h3 className="text-xl font-bold text-white mb-3">📊 Scalable</h3>
            <p className="text-purple-100 text-sm">Handles millions of images efficiently</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ArchitectureDiagram;