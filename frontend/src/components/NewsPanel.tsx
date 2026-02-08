import { useState, useEffect } from 'react';
import type { NewsArticle } from '../types/stock';
import { getNews } from '../services/api';

export default function NewsPanel() {
  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadNews();
  }, []);

  const loadNews = async (keyword?: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await getNews({ keyword, limit: 15 });
      setArticles(response.articles);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load news');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadNews(searchTerm || undefined);
  };

  const formatDate = (dateStr: string | undefined) => {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
    });
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-gray-900">Industry News</h2>
        <button
          onClick={() => loadNews()}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          Refresh
        </button>
      </div>

      {/* Search */}
      <form onSubmit={handleSearch} className="mb-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search news..."
            className="input flex-1 text-sm"
          />
          <button type="submit" className="btn btn-secondary text-sm">
            Search
          </button>
        </div>
      </form>

      {/* Loading State */}
      {isLoading && (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-1/4"></div>
            </div>
          ))}
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="text-red-600 text-sm py-4">
          {error}
        </div>
      )}

      {/* News List */}
      {!isLoading && !error && (
        <div className="space-y-4 max-h-96 overflow-y-auto">
          {articles.length === 0 ? (
            <p className="text-gray-500 text-sm">No news articles found.</p>
          ) : (
            articles.map((article, index) => (
              <article key={index} className="border-b border-gray-100 pb-3 last:border-0">
                <a
                  href={article.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block hover:bg-gray-50 -mx-2 px-2 py-1 rounded"
                >
                  <h3 className="text-sm font-medium text-gray-900 line-clamp-2 hover:text-blue-600">
                    {article.title}
                  </h3>
                  <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
                    <span className="font-medium">{article.source}</span>
                    <span>•</span>
                    <span>{formatDate(article.published)}</span>
                    {article.relevance_score > 30 && (
                      <>
                        <span>•</span>
                        <span className="text-green-600">
                          Relevance: {article.relevance_score}
                        </span>
                      </>
                    )}
                  </div>
                </a>
              </article>
            ))
          )}
        </div>
      )}
    </div>
  );
}
