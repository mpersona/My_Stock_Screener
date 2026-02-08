import { useState } from 'react';
import type { Stock, ScreenerFilters } from '../types/stock';
import { runScreener, addToWatchlist, initializeCache } from '../services/api';
import ScreenerForm from '../components/ScreenerForm';
import StockTable from '../components/StockTable';
import NewsPanel from '../components/NewsPanel';

export default function Dashboard() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [isInitializing, setIsInitializing] = useState(false);

  const handleScreen = async (filters: ScreenerFilters) => {
    setIsLoading(true);
    setError(null);
    setMessage(null);
    try {
      const response = await runScreener(filters);
      setStocks(response.results);
      if (response.count === 0) {
        setMessage('No stocks match your criteria. Try adjusting filters or initialize the cache.');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Screening failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAddToWatchlist = async (stock: Stock) => {
    try {
      await addToWatchlist({
        ticker: stock.ticker,
        sector: stock.sector,
      });
      setMessage(`Added ${stock.ticker} to watchlist`);
      setTimeout(() => setMessage(null), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add to watchlist');
    }
  };

  const handleInitialize = async () => {
    setIsInitializing(true);
    setError(null);
    setMessage('Initializing cache... This may take a few minutes.');
    try {
      const result = await initializeCache();
      if (result.action === 'none') {
        setMessage('Cache already populated. Run a screen to see results.');
      } else {
        setMessage('Cache initialized! Run a screen to see results.');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Initialization failed');
      setMessage(null);
    } finally {
      setIsInitializing(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
      {/* Left Column - Filters & News */}
      <div className="lg:col-span-1 space-y-6">
        <ScreenerForm onSubmit={handleScreen} isLoading={isLoading} />

        {/* Initialize Cache Button */}
        <div className="card">
          <h3 className="text-sm font-medium text-gray-700 mb-2">First Time?</h3>
          <p className="text-xs text-gray-500 mb-3">
            Initialize the cache to fetch stock data from Yahoo Finance.
          </p>
          <button
            onClick={handleInitialize}
            disabled={isInitializing}
            className="btn btn-secondary w-full text-sm disabled:opacity-50"
          >
            {isInitializing ? 'Initializing...' : 'Initialize Cache'}
          </button>
        </div>

        <NewsPanel />
      </div>

      {/* Right Column - Results */}
      <div className="lg:col-span-3">
        {/* Messages */}
        {error && (
          <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}
        {message && (
          <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-md text-blue-700">
            {message}
          </div>
        )}

        {/* Results Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">
            Screening Results
            {stocks.length > 0 && (
              <span className="ml-2 text-sm font-normal text-gray-500">
                ({stocks.length} stocks)
              </span>
            )}
          </h2>
        </div>

        {/* Results Table */}
        <StockTable
          stocks={stocks}
          onAddToWatchlist={handleAddToWatchlist}
          isLoading={isLoading}
        />

        {/* Help Text */}
        {stocks.length === 0 && !isLoading && !error && (
          <div className="mt-4 text-center text-sm text-gray-500">
            <p>Use the filters on the left and click "Run Screener" to find stocks.</p>
            <p className="mt-1">
              If you haven't initialized the cache yet, click "Initialize Cache" first.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
