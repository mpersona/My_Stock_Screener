/**
 * TypeScript interfaces for the Stock Screener application.
 */

// Stock data from the screener
export interface Stock {
  ticker: string;
  name: string;
  sector: string;
  sub_sector?: string;
  market_cap?: number;
  price?: number;
  ma_50?: number;
  ma_200?: number;
  avg_volume?: number;
  current_volume?: number;
  price_vs_ma50?: number;
  volume_vs_avg?: number;
  last_updated?: string;
  score?: number;
}

// Stock from the universe (basic info only)
export interface StockInfo {
  ticker: string;
  name: string;
  sector: string;
  sub_sector?: string;
}

// Watchlist item
export interface WatchlistItem {
  id: number;
  ticker: string;
  sector?: string;
  entry_trigger?: string;
  stop_level?: number;
  target_price?: number;
  notes?: string;
  rating?: number;
  added_date?: string;
  last_reviewed?: string;
}

// For creating a new watchlist item
export interface WatchlistCreate {
  ticker: string;
  sector?: string;
  entry_trigger?: string;
  stop_level?: number;
  target_price?: number;
  notes?: string;
  rating?: number;
}

// For updating a watchlist item
export interface WatchlistUpdate {
  sector?: string;
  entry_trigger?: string;
  stop_level?: number;
  target_price?: number;
  notes?: string;
  rating?: number;
}

// News article
export interface NewsArticle {
  title: string;
  link: string;
  source: string;
  published?: string;
  summary: string;
  relevance_score: number;
}

// Screener filters
export interface ScreenerFilters {
  min_market_cap?: number;
  max_market_cap?: number;
  sectors?: string[];
  above_ma50?: boolean;
  above_ma200?: boolean;
  above_avg_volume?: boolean;
}

// API response types
export interface ScreenerResponse {
  filters: ScreenerFilters;
  results: Stock[];
  count: number;
  timestamp: string;
}

export interface WatchlistResponse {
  items: WatchlistItem[];
  count: number;
}

export interface NewsResponse {
  articles: NewsArticle[];
  count: number;
  sources: string[];
}

export interface UniverseResponse {
  stocks: StockInfo[];
  count: number;
}

export interface FilterOptions {
  sectors: string[];
  sub_sectors: string[];
  market_cap: {
    min: number;
    max: number;
    default_min: number;
    default_max: number;
    presets: Array<{
      label: string;
      min: number;
      max: number;
    }>;
  };
  technical_filters: Array<{
    id: string;
    label: string;
  }>;
}
