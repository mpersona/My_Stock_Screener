/**
 * API service for communicating with the Stock Screener backend.
 */
import type {
  ScreenerResponse,
  ScreenerFilters,
  WatchlistResponse,
  WatchlistItem,
  WatchlistCreate,
  WatchlistUpdate,
  NewsResponse,
  UniverseResponse,
  FilterOptions,
} from '../types/stock';

const API_BASE = '/api';

/**
 * Helper function for making API requests.
 */
async function fetchApi<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

// ============ Screener API ============

/**
 * Run a stock screening scan with filters.
 */
export async function runScreener(filters: ScreenerFilters = {}): Promise<ScreenerResponse> {
  const params = new URLSearchParams();

  if (filters.min_market_cap) params.set('min_market_cap', String(filters.min_market_cap));
  if (filters.max_market_cap) params.set('max_market_cap', String(filters.max_market_cap));
  if (filters.sectors?.length) params.set('sectors', filters.sectors.join(','));
  if (filters.above_ma50 !== undefined) params.set('above_ma50', String(filters.above_ma50));
  if (filters.above_ma200 !== undefined) params.set('above_ma200', String(filters.above_ma200));
  if (filters.above_avg_volume !== undefined) params.set('above_avg_volume', String(filters.above_avg_volume));

  const query = params.toString();
  return fetchApi<ScreenerResponse>(`/screener/scan${query ? `?${query}` : ''}`);
}

/**
 * Get the stock universe (all available stocks).
 */
export async function getUniverse(): Promise<UniverseResponse> {
  return fetchApi<UniverseResponse>('/screener/universe');
}

/**
 * Get available filter options.
 */
export async function getFilterOptions(): Promise<FilterOptions> {
  return fetchApi<FilterOptions>('/screener/filters');
}

/**
 * Initialize the stock cache (fetches data from Yahoo Finance).
 */
export async function initializeCache(): Promise<{ action: string; message?: string }> {
  return fetchApi('/screener/cache/initialize', { method: 'POST' });
}

/**
 * Refresh all stock data.
 */
export async function refreshCache(): Promise<{ message: string; result: unknown }> {
  return fetchApi('/screener/cache/refresh', { method: 'POST' });
}

// ============ Watchlist API ============

/**
 * Get all watchlist items.
 */
export async function getWatchlist(): Promise<WatchlistResponse> {
  return fetchApi<WatchlistResponse>('/watchlist');
}

/**
 * Add a stock to the watchlist.
 */
export async function addToWatchlist(item: WatchlistCreate): Promise<{ message: string; item: WatchlistItem }> {
  return fetchApi('/watchlist', {
    method: 'POST',
    body: JSON.stringify(item),
  });
}

/**
 * Update a watchlist item.
 */
export async function updateWatchlistItem(
  id: number,
  update: WatchlistUpdate
): Promise<{ message: string; item: WatchlistItem }> {
  return fetchApi(`/watchlist/${id}`, {
    method: 'PUT',
    body: JSON.stringify(update),
  });
}

/**
 * Delete a watchlist item.
 */
export async function deleteWatchlistItem(id: number): Promise<{ message: string; ticker: string }> {
  return fetchApi(`/watchlist/${id}`, { method: 'DELETE' });
}

/**
 * Export watchlist as CSV (returns blob URL).
 */
export async function exportWatchlistCsv(): Promise<string> {
  const response = await fetch(`${API_BASE}/watchlist/export/csv`);
  if (!response.ok) throw new Error('Export failed');

  const blob = await response.blob();
  return URL.createObjectURL(blob);
}

// ============ News API ============

/**
 * Get news feed.
 */
export async function getNews(options: {
  source?: string;
  keyword?: string;
  limit?: number;
} = {}): Promise<NewsResponse> {
  const params = new URLSearchParams();

  if (options.source) params.set('source', options.source);
  if (options.keyword) params.set('keyword', options.keyword);
  if (options.limit) params.set('limit', String(options.limit));

  const query = params.toString();
  return fetchApi<NewsResponse>(`/news/feed${query ? `?${query}` : ''}`);
}

/**
 * Search news articles.
 */
export async function searchNews(query: string, limit = 20): Promise<NewsResponse> {
  const params = new URLSearchParams({ query, limit: String(limit) });
  return fetchApi<NewsResponse>(`/news/search?${params}`);
}

/**
 * Get available news sources.
 */
export async function getNewsSources(): Promise<{
  sources: Array<{ name: string; url: string }>;
  relevance_keywords: string[];
}> {
  return fetchApi('/news/sources');
}
