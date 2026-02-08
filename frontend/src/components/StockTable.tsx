import type { Stock } from '../types/stock';

interface StockTableProps {
  stocks: Stock[];
  onAddToWatchlist: (stock: Stock) => void;
  isLoading?: boolean;
}

function formatNumber(num: number | undefined, decimals = 2): string {
  if (num === undefined || num === null) return '-';
  return num.toFixed(decimals);
}

function formatMarketCap(cap: number | undefined): string {
  if (!cap) return '-';
  if (cap >= 1e12) return `$${(cap / 1e12).toFixed(2)}T`;
  if (cap >= 1e9) return `$${(cap / 1e9).toFixed(2)}B`;
  if (cap >= 1e6) return `$${(cap / 1e6).toFixed(2)}M`;
  return `$${cap.toLocaleString()}`;
}

function getScoreClass(score: number | undefined): string {
  if (!score) return '';
  if (score >= 70) return 'score-high';
  if (score >= 50) return 'score-medium';
  return 'score-low';
}

export default function StockTable({ stocks, onAddToWatchlist, isLoading }: StockTableProps) {
  if (isLoading) {
    return (
      <div className="card">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-1/4"></div>
          <div className="space-y-2">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="h-10 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (stocks.length === 0) {
    return (
      <div className="card text-center py-8">
        <p className="text-gray-500">
          No stocks found. Try adjusting your filters or initialize the cache first.
        </p>
      </div>
    );
  }

  return (
    <div className="card overflow-hidden">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead>
            <tr>
              <th className="table-header px-4 py-3">Ticker</th>
              <th className="table-header px-4 py-3">Name</th>
              <th className="table-header px-4 py-3">Sector</th>
              <th className="table-header px-4 py-3">Price</th>
              <th className="table-header px-4 py-3">Market Cap</th>
              <th className="table-header px-4 py-3">vs 50MA</th>
              <th className="table-header px-4 py-3">Score</th>
              <th className="table-header px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {stocks.map((stock) => (
              <tr key={stock.ticker} className="hover:bg-gray-50">
                <td className="px-4 py-3 font-medium text-blue-600">
                  {stock.ticker}
                </td>
                <td className="px-4 py-3 text-sm text-gray-900 max-w-xs truncate">
                  {stock.name}
                </td>
                <td className="px-4 py-3 text-sm text-gray-600">
                  {stock.sector}
                </td>
                <td className="px-4 py-3 text-sm text-gray-900">
                  ${formatNumber(stock.price)}
                </td>
                <td className="px-4 py-3 text-sm text-gray-900">
                  {formatMarketCap(stock.market_cap)}
                </td>
                <td className={`px-4 py-3 text-sm ${
                  stock.price_vs_ma50 && stock.price_vs_ma50 > 0
                    ? 'text-green-600'
                    : 'text-red-600'
                }`}>
                  {stock.price_vs_ma50 !== undefined
                    ? `${stock.price_vs_ma50 > 0 ? '+' : ''}${formatNumber(stock.price_vs_ma50)}%`
                    : '-'}
                </td>
                <td className={`px-4 py-3 text-sm ${getScoreClass(stock.score)}`}>
                  {stock.score !== undefined ? Math.round(stock.score) : '-'}
                </td>
                <td className="px-4 py-3">
                  <button
                    onClick={() => onAddToWatchlist(stock)}
                    className="text-sm text-blue-600 hover:text-blue-800 font-medium"
                  >
                    + Watch
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
