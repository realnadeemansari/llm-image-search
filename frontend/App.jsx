import React, { useState } from 'react';
import { Search, Loader, Image as ImageIcon, Zap, Clock } from 'lucide-react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

function App() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState(null);
  const [processingTime, setProcessingTime] = useState(null);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/search`, {
        query: query,
        top_k: 5,
        include_explanation: true
      });
      
      setResults(response.data.results);
      setProcessingTime(response.data.processing_time);
    } catch (error) {
      console.error('Search error:', error);
      alert('Search failed. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const exampleQueries = [
    'sunset over mountains',
    'person smiling',
    'city skyline at night',
    'flowers in a garden',
    'dog playing in park'
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-black/30 backdrop-blur-lg border-b border-purple-500/30">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <ImageIcon className="w-8 h-8 text-purple-400" />
              <h1 className="text-3xl font-bold text-white">Visual Search</h1>
            </div>
            <div className="flex items-center space-x-2 text-purple-300">
              <Zap className="w-5 h-5" />
              <span className="text-sm">AI-Powered</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-12">
        {/* Search Section */}
        <div className="mb-12">
          <div className="text-center mb-8">
            <h2 className="text-4xl font-bold text-white mb-4">
              Search 25,000+ Images with AI
            </h2>
            <p className="text-xl text-purple-200">
              Describe what you're looking for in natural language
            </p>
          </div>

          {/* Search Bar */}
          <form onSubmit={handleSearch} className="max-w-3xl mx-auto mb-6">
            <div className="relative">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., 'sunset over ocean', 'happy family photo', 'modern architecture'..."
                className="w-full px-6 py-4 pr-14 rounded-full bg-white/10 backdrop-blur-lg border-2 border-purple-500/50 text-white placeholder-purple-300 focus:outline-none focus:border-purple-400 text-lg"
              />
              <button
                type="submit"
                disabled={loading}
                className="absolute right-2 top-1/2 -translate-y-1/2 bg-purple-600 hover:bg-purple-700 disabled:bg-purple-800 text-white p-3 rounded-full transition-colors"
              >
                {loading ? (
                  <Loader className="w-6 h-6 animate-spin" />
                ) : (
                  <Search className="w-6 h-6" />
                )}
              </button>
            </div>
          </form>

          {/* Example Queries */}
          <div className="max-w-3xl mx-auto">
            <p className="text-purple-300 text-sm mb-3">Try these examples:</p>
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((ex, idx) => (
                <button
                  key={idx}
                  onClick={() => setQuery(ex)}
                  className="px-4 py-2 bg-purple-600/30 hover:bg-purple-600/50 text-purple-200 rounded-full text-sm transition-colors"
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Processing Time */}
        {processingTime && (
          <div className="max-w-3xl mx-auto mb-8 text-center">
            <div className="inline-flex items-center space-x-2 bg-green-600/20 px-4 py-2 rounded-full">
              <Clock className="w-4 h-4 text-green-400" />
              <span className="text-green-300 text-sm">
                Search completed in {processingTime.toFixed(2)}s
              </span>
            </div>
          </div>
        )}

        {/* Results Grid */}
        {results.length > 0 && (
          <div className="space-y-8">
            <h3 className="text-2xl font-bold text-white">
              Top {results.length} Results for "{query}"
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {results.map((result, idx) => (
                <div
                  key={idx}
                  className="bg-slate-800/50 backdrop-blur-lg rounded-xl overflow-hidden border-2 border-purple-500/30 hover:border-purple-400/60 transition-all hover:scale-105 hover:shadow-2xl hover:shadow-purple-500/30"
                >
                  {/* Image */}
                  <div className="relative aspect-video bg-slate-700">
                    <img
                      src={`${API_BASE}${result.path}`}
                      alt={result.filename}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.target.src = 'https://via.placeholder.com/400x300?text=Image+Not+Found';
                      }}
                    />
                    {/* Rank Badge */}
                    <div className="absolute top-3 left-3 bg-purple-600 text-white px-3 py-1 rounded-full font-bold text-sm">
                      #{result.rank}
                    </div>
                    {/* Similarity Score */}
                    <div className="absolute top-3 right-3 bg-black/70 text-white px-3 py-1 rounded-full text-xs">
                      {(result.similarity * 100).toFixed(1)}% match
                    </div>
                  </div>

                  {/* Details */}
                  <div className="p-4">
                    <p className="text-gray-400 text-xs mb-2">{result.filename}</p>
                    
                    {/* Explanation */}
                    {result.explanation && (
                      <div className="bg-purple-900/30 p-3 rounded-lg border border-purple-500/20">
                        <p className="text-purple-200 text-sm leading-relaxed">
                          {result.explanation}
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Empty State */}
        {!loading && results.length === 0 && (
          <div className="text-center py-20">
            <ImageIcon className="w-20 h-20 text-purple-400 mx-auto mb-4 opacity-50" />
            <p className="text-xl text-purple-300">
              Enter a search query to find relevant images
            </p>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-black/30 backdrop-blur-lg border-t border-purple-500/30 mt-20">
        <div className="max-w-7xl mx-auto px-4 py-8 text-center">
          <p className="text-purple-300">
            Powered by CLIP & FAISS | Enterprise Visual Search System
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;