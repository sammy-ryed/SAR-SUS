/**
 * Version History Component
 */
'use client';

import { useState, useEffect } from 'react';
import { apiClient } from '@/lib/api';
import { SARVersion } from '@/lib/types';
import { formatDate } from '@/lib/utils';

interface VersionHistoryProps {
  narrativeId: number;
  onVersionSelect?: (version: SARVersion) => void;
}

export default function VersionHistory({ narrativeId, onVersionSelect }: VersionHistoryProps) {
  const [versions, setVersions] = useState<SARVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedVersion, setSelectedVersion] = useState<number | null>(null);

  useEffect(() => {
    loadVersions();
  }, [narrativeId]);

  const loadVersions = async () => {
    try {
      const data = await apiClient.getVersions(narrativeId);
      setVersions(data);
    } catch (error) {
      console.error('Failed to load versions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleVersionClick = (version: SARVersion) => {
    setSelectedVersion(version.id);
    if (onVersionSelect) {
      onVersionSelect(version);
    }
  };

  if (loading) {
    return <div className="p-4 text-center text-gray-500">Loading versions...</div>;
  }

  return (
    <div className="bg-white rounded-lg shadow-md">
      <div className="p-4 border-b border-gray-200">
        <h3 className="font-semibold text-lg">Version History</h3>
        <p className="text-sm text-gray-500">{versions.length} version(s)</p>
      </div>

      <div className="divide-y divide-gray-200 max-h-96 overflow-y-auto">
        {versions.map((version) => (
          <div
            key={version.id}
            onClick={() => handleVersionClick(version)}
            className={`p-4 cursor-pointer hover:bg-gray-50 transition-colors ${
              selectedVersion === version.id ? 'bg-blue-50 border-l-4 border-blue-600' : ''
            }`}
          >
            <div className="flex justify-between items-start mb-1">
              <span className="font-semibold text-gray-900">
                Version {version.version_number}
              </span>
              <span className="text-xs text-gray-500">{formatDate(version.created_at)}</span>
            </div>

            <div className="text-sm text-gray-600 mb-1">
              <span className="font-medium">Editor:</span> {version.editor_name}
            </div>

            {version.change_description && (
              <div className="text-sm text-gray-500 italic">
                {version.change_description}
              </div>
            )}
          </div>
        ))}

        {versions.length === 0 && (
          <div className="p-8 text-center text-gray-500">No versions found</div>
        )}
      </div>
    </div>
  );
}
