/**
 * Detection Panel Component
 */
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiClient } from '@/lib/api';
import { SuspiciousActivityGroup } from '@/lib/types';
import { formatCurrency } from '@/lib/utils';

export default function DetectionPanel() {
  const router = useRouter();
  const [detecting, setDetecting] = useState(false);
  const [results, setResults] = useState<SuspiciousActivityGroup[]>([]);
  const [error, setError] = useState<string | null>(null);

  const handleDetect = async () => {
    setDetecting(true);
    setError(null);
    try {
      const suspiciousGroups = await apiClient.detectSuspicious();
      setResults(suspiciousGroups);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Detection failed');
    } finally {
      setDetecting(false);
    }
  };

  const handleGenerateSAR = async (group: SuspiciousActivityGroup) => {
    try {
      const sar = await apiClient.generateSAR({
        transaction_ids: group.transaction_ids,
        editor_name: 'System',
      });
      
      // Navigate to SAR editor
      router.push(`/sar/${sar.id}`);
    } catch (err) {
      alert('Failed to generate SAR: ' + (err instanceof Error ? err.message : 'Unknown error'));
    }
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h3 className="text-lg font-semibold mb-4">Suspicious Activity Detection</h3>

      <button
        onClick={handleDetect}
        disabled={detecting}
        className="w-full bg-red-600 text-white py-3 px-4 rounded-md
          hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed
          transition-colors font-semibold"
      >
        {detecting ? 'Detecting...' : 'Run Detection'}
      </button>

      {error && (
        <div className="mt-4 p-3 rounded-md bg-red-50 text-red-800 border border-red-200">
          {error}
        </div>
      )}

      {results.length > 0 && (
        <div className="mt-6 space-y-4">
          <div className="text-sm font-medium text-gray-700">
            Found {results.length} suspicious activity group(s)
          </div>

          {results.map((group, index) => (
            <div key={index} className="border rounded-lg p-4 bg-red-50">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <h4 className="font-semibold text-gray-900">{group.customer_name}</h4>
                  <p className="text-xs text-gray-500">Account: {group.account_id}</p>
                </div>
                <span className="px-2 py-1 text-xs font-semibold rounded bg-red-200 text-red-900">
                  {group.pattern_type}
                </span>
              </div>

              <p className="text-sm text-gray-700 mb-2">{group.reason}</p>

              <div className="flex justify-between items-center mt-3 pt-3 border-t border-red-200">
                <div className="text-sm">
                  <span className="text-gray-600">Transactions: </span>
                  <span className="font-semibold">{group.transaction_ids.length}</span>
                  <span className="text-gray-600 ml-3">Total: </span>
                  <span className="font-semibold">{formatCurrency(group.total_amount)}</span>
                </div>

                <button
                  onClick={() => handleGenerateSAR(group)}
                  className="bg-blue-600 text-white px-4 py-1 rounded text-sm hover:bg-blue-700"
                >
                  Generate SAR
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
