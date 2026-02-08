import { useState, useEffect } from 'react';
import type { WatchlistItem } from '../types/stock';
import { getWatchlist, exportWatchlistCsv } from '../services/api';
import WatchlistPanel from '../components/WatchlistPanel';

export default function Watchlist() {
  const [items, setItems] = useState<WatchlistItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadWatchlist = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await getWatchlist();
      setItems(response.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load watchlist');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadWatchlist();
  }, []);

  const handleExport = async () => {
    try {
      const blobUrl = await exportWatchlistCsv();
      const link = document.createElement('a');
      link.href = blobUrl;
      link.download = `watchlist_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(blobUrl);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Export failed');
    }
  };

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Watchlist</h1>
          <p className="text-sm text-gray-500 mt-1">
            Track your favorite stocks with notes and triggers
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={loadWatchlist}
            className="btn btn-secondary"
            disabled={isLoading}
          >
            Refresh
          </button>
          <button
            onClick={handleExport}
            className="btn btn-primary"
            disabled={items.length === 0}
          >
            Export CSV
          </button>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
          {error}
        </div>
      )}

      {/* Loading State */}
      {isLoading ? (
        <div className="card">
          <div className="animate-pulse space-y-4">
            <div className="h-4 bg-gray-200 rounded w-1/4"></div>
            <div className="space-y-2">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-12 bg-gray-200 rounded"></div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <WatchlistPanel items={items} onUpdate={loadWatchlist} />
      )}

      {/* Stats */}
      {!isLoading && items.length > 0 && (
        <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="card text-center">
            <p className="text-2xl font-bold text-gray-900">{items.length}</p>
            <p className="text-sm text-gray-500">Total Stocks</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-gray-900">
              {new Set(items.map((i) => i.sector).filter(Boolean)).size}
            </p>
            <p className="text-sm text-gray-500">Sectors</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-gray-900">
              {items.filter((i) => i.rating && i.rating >= 4).length}
            </p>
            <p className="text-sm text-gray-500">High Rated (4+)</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-gray-900">
              {items.filter((i) => i.entry_trigger).length}
            </p>
            <p className="text-sm text-gray-500">With Triggers</p>
          </div>
        </div>
      )}
    </div>
  );
}
