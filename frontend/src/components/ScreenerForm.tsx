import { useState, useEffect } from 'react';
import type { ScreenerFilters, FilterOptions } from '../types/stock';
import { getFilterOptions } from '../services/api';

interface ScreenerFormProps {
  onSubmit: (filters: ScreenerFilters) => void;
  isLoading: boolean;
}

export default function ScreenerForm({ onSubmit, isLoading }: ScreenerFormProps) {
  const [filters, setFilters] = useState<ScreenerFilters>({});
  const [options, setOptions] = useState<FilterOptions | null>(null);
  const [selectedSectors, setSelectedSectors] = useState<string[]>([]);

  useEffect(() => {
    getFilterOptions()
      .then(setOptions)
      .catch(console.error);
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      ...filters,
      sectors: selectedSectors.length > 0 ? selectedSectors : undefined,
    });
  };

  const toggleSector = (sector: string) => {
    setSelectedSectors((prev) =>
      prev.includes(sector)
        ? prev.filter((s) => s !== sector)
        : [...prev, sector]
    );
  };

  const handlePreset = (min: number, max: number) => {
    setFilters((prev) => ({ ...prev, min_market_cap: min, max_market_cap: max }));
  };

  return (
    <form onSubmit={handleSubmit} className="card space-y-4">
      <h2 className="text-lg font-semibold text-gray-900">Screening Filters</h2>

      {/* Market Cap Presets */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Market Cap
        </label>
        <div className="flex flex-wrap gap-2">
          {options?.market_cap.presets.map((preset) => (
            <button
              key={preset.label}
              type="button"
              onClick={() => handlePreset(preset.min, preset.max)}
              className={`px-3 py-1 text-sm rounded-full border ${
                filters.min_market_cap === preset.min &&
                filters.max_market_cap === preset.max
                  ? 'bg-blue-100 border-blue-500 text-blue-700'
                  : 'border-gray-300 text-gray-600 hover:bg-gray-100'
              }`}
            >
              {preset.label}
            </button>
          ))}
        </div>
      </div>

      {/* Sectors */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Sectors
        </label>
        <div className="flex flex-wrap gap-2">
          {options?.sectors.map((sector) => (
            <button
              key={sector}
              type="button"
              onClick={() => toggleSector(sector)}
              className={`px-3 py-1 text-sm rounded-full border ${
                selectedSectors.includes(sector)
                  ? 'bg-blue-100 border-blue-500 text-blue-700'
                  : 'border-gray-300 text-gray-600 hover:bg-gray-100'
              }`}
            >
              {sector}
            </button>
          ))}
        </div>
        {selectedSectors.length === 0 && (
          <p className="text-xs text-gray-500 mt-1">All sectors selected</p>
        )}
      </div>

      {/* Technical Filters */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Technical Filters
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={filters.above_ma50 === true}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  above_ma50: e.target.checked ? true : undefined,
                }))
              }
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-600">
              Price above 50-day MA
            </span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={filters.above_ma200 === true}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  above_ma200: e.target.checked ? true : undefined,
                }))
              }
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-600">
              Price above 200-day MA
            </span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={filters.above_avg_volume === true}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  above_avg_volume: e.target.checked ? true : undefined,
                }))
              }
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-600">
              Volume above average
            </span>
          </label>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading}
        className="btn btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isLoading ? 'Scanning...' : 'Run Screener'}
      </button>
    </form>
  );
}
