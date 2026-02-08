import { useState } from 'react';
import type { WatchlistItem, WatchlistUpdate } from '../types/stock';
import { updateWatchlistItem, deleteWatchlistItem } from '../services/api';

interface WatchlistPanelProps {
  items: WatchlistItem[];
  onUpdate: () => void;
}

export default function WatchlistPanel({ items, onUpdate }: WatchlistPanelProps) {
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editForm, setEditForm] = useState<WatchlistUpdate>({});

  const handleEdit = (item: WatchlistItem) => {
    setEditingId(item.id);
    setEditForm({
      entry_trigger: item.entry_trigger || '',
      stop_level: item.stop_level,
      target_price: item.target_price,
      notes: item.notes || '',
      rating: item.rating,
    });
  };

  const handleSave = async () => {
    if (!editingId) return;
    try {
      await updateWatchlistItem(editingId, editForm);
      setEditingId(null);
      onUpdate();
    } catch (error) {
      console.error('Failed to update:', error);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Remove from watchlist?')) return;
    try {
      await deleteWatchlistItem(id);
      onUpdate();
    } catch (error) {
      console.error('Failed to delete:', error);
    }
  };

  const formatDate = (dateStr: string | undefined) => {
    if (!dateStr) return '-';
    return new Date(dateStr).toLocaleDateString();
  };

  const renderRating = (rating: number | undefined) => {
    if (!rating) return '-';
    return '★'.repeat(rating) + '☆'.repeat(5 - rating);
  };

  if (items.length === 0) {
    return (
      <div className="card text-center py-8">
        <p className="text-gray-500">
          Your watchlist is empty. Add stocks from the screener.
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
              <th className="table-header px-4 py-3">Sector</th>
              <th className="table-header px-4 py-3">Entry Trigger</th>
              <th className="table-header px-4 py-3">Stop</th>
              <th className="table-header px-4 py-3">Target</th>
              <th className="table-header px-4 py-3">Rating</th>
              <th className="table-header px-4 py-3">Added</th>
              <th className="table-header px-4 py-3">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {items.map((item) => (
              <tr key={item.id} className="hover:bg-gray-50">
                {editingId === item.id ? (
                  // Edit Mode
                  <>
                    <td className="px-4 py-3 font-medium text-blue-600">
                      {item.ticker}
                    </td>
                    <td className="px-4 py-3 text-sm">{item.sector || '-'}</td>
                    <td className="px-4 py-3">
                      <input
                        type="text"
                        value={editForm.entry_trigger || ''}
                        onChange={(e) =>
                          setEditForm((f) => ({ ...f, entry_trigger: e.target.value }))
                        }
                        className="input text-sm w-full"
                        placeholder="Entry trigger..."
                      />
                    </td>
                    <td className="px-4 py-3">
                      <input
                        type="number"
                        value={editForm.stop_level || ''}
                        onChange={(e) =>
                          setEditForm((f) => ({
                            ...f,
                            stop_level: e.target.value ? parseFloat(e.target.value) : undefined,
                          }))
                        }
                        className="input text-sm w-20"
                        placeholder="Stop"
                      />
                    </td>
                    <td className="px-4 py-3">
                      <input
                        type="number"
                        value={editForm.target_price || ''}
                        onChange={(e) =>
                          setEditForm((f) => ({
                            ...f,
                            target_price: e.target.value ? parseFloat(e.target.value) : undefined,
                          }))
                        }
                        className="input text-sm w-20"
                        placeholder="Target"
                      />
                    </td>
                    <td className="px-4 py-3">
                      <select
                        value={editForm.rating || ''}
                        onChange={(e) =>
                          setEditForm((f) => ({
                            ...f,
                            rating: e.target.value ? parseInt(e.target.value) : undefined,
                          }))
                        }
                        className="input text-sm"
                      >
                        <option value="">-</option>
                        {[1, 2, 3, 4, 5].map((n) => (
                          <option key={n} value={n}>
                            {n}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td className="px-4 py-3 text-sm">{formatDate(item.added_date)}</td>
                    <td className="px-4 py-3 space-x-2">
                      <button
                        onClick={handleSave}
                        className="text-sm text-green-600 hover:text-green-800 font-medium"
                      >
                        Save
                      </button>
                      <button
                        onClick={() => setEditingId(null)}
                        className="text-sm text-gray-600 hover:text-gray-800"
                      >
                        Cancel
                      </button>
                    </td>
                  </>
                ) : (
                  // View Mode
                  <>
                    <td className="px-4 py-3 font-medium text-blue-600">
                      {item.ticker}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {item.sector || '-'}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900 max-w-xs truncate">
                      {item.entry_trigger || '-'}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900">
                      {item.stop_level ? `$${item.stop_level.toFixed(2)}` : '-'}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900">
                      {item.target_price ? `$${item.target_price.toFixed(2)}` : '-'}
                    </td>
                    <td className="px-4 py-3 text-sm text-yellow-500">
                      {renderRating(item.rating)}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {formatDate(item.added_date)}
                    </td>
                    <td className="px-4 py-3 space-x-2">
                      <button
                        onClick={() => handleEdit(item)}
                        className="text-sm text-blue-600 hover:text-blue-800 font-medium"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => handleDelete(item.id)}
                        className="text-sm text-red-600 hover:text-red-800"
                      >
                        Remove
                      </button>
                    </td>
                  </>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
