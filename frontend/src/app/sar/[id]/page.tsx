/**
 * SAR Editor Page - View and edit SAR narratives
 */
'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { apiClient } from '@/lib/api';
import { SARNarrative, SARVersion } from '@/lib/types';
import { formatDateOnly, getStatusColor } from '@/lib/utils';
import VersionHistory from '@/app/components/VersionHistory';

export default function SAREditorPage() {
  const params = useParams();
  const router = useRouter();
  const sarId = Number(params.id);

  const [sar, setSar] = useState<SARNarrative | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [editorName, setEditorName] = useState('');
  const [changeDescription, setChangeDescription] = useState('');
  const [showVersions, setShowVersions] = useState(false);
  const [selectedVersion, setSelectedVersion] = useState<SARVersion | null>(null);

  // Editable fields
  const [summary, setSummary] = useState('');
  const [customerBehavior, setCustomerBehavior] = useState('');
  const [suspiciousPattern, setSuspiciousPattern] = useState('');
  const [riskExplanation, setRiskExplanation] = useState('');
  const [transactionTimeline, setTransactionTimeline] = useState('');

  useEffect(() => {
    loadSAR();
  }, [sarId]);

  const loadSAR = async () => {
    try {
      const data = await apiClient.getSAR(sarId);
      setSar(data);
      setSummary(data.summary);
      setCustomerBehavior(data.customer_behavior);
      setSuspiciousPattern(data.suspicious_pattern);
      setRiskExplanation(data.risk_explanation);
      setTransactionTimeline(data.transaction_timeline);
    } catch (error) {
      console.error('Failed to load SAR:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveVersion = async () => {
    if (!editorName.trim()) {
      alert('Please enter your name');
      return;
    }

    setSaving(true);
    try {
      await apiClient.saveSAR({
        narrative_id: sarId,
        editor_name: editorName,
        change_description: changeDescription || undefined,
        summary,
        customer_behavior: customerBehavior,
        suspicious_pattern: suspiciousPattern,
        risk_explanation: riskExplanation,
        transaction_timeline: transactionTimeline,
      });

      alert('Version saved successfully!');
      setChangeDescription('');
      loadSAR();
    } catch (error) {
      alert('Failed to save version: ' + (error instanceof Error ? error.message : 'Unknown error'));
    } finally {
      setSaving(false);
    }
  };

  const handleVersionSelect = (version: SARVersion) => {
    setSelectedVersion(version);
    setSummary(version.summary);
    setCustomerBehavior(version.customer_behavior);
    setSuspiciousPattern(version.suspicious_pattern);
    setRiskExplanation(version.risk_explanation);
    setTransactionTimeline(version.transaction_timeline);
  };

  const handleExportJSON = () => {
    window.open(apiClient.getExportJSONUrl(sarId), '_blank');
  };

  const handleExportPDF = () => {
    window.open(apiClient.getExportPDFUrl(sarId), '_blank');
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-gray-500">Loading...</div>
      </div>
    );
  }

  if (!sar) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-red-600">SAR not found</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">SAR Editor</h1>
              <p className="text-sm text-gray-500">SAR #{sar.id} - {sar.customer_name}</p>
            </div>
            <nav className="flex gap-4">
              <Link href="/" className="text-gray-600 hover:text-gray-800 font-medium">
                Dashboard
              </Link>
              <Link href="/sar-list" className="text-gray-600 hover:text-gray-800 font-medium">
                SAR Reports
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Main Editor - 3 columns */}
          <div className="lg:col-span-3 space-y-6">
            {/* SAR Info Card */}
            <div className="bg-white p-6 rounded-lg shadow-md">
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div>
                  <label className="text-sm font-medium text-gray-500">Account ID</label>
                  <p className="text-gray-900">{sar.account_id}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-500">Customer Name</label>
                  <p className="text-gray-900">{sar.customer_name}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-500">Status</label>
                  <p>
                    <span className={`px-2 py-1 text-xs font-semibold rounded ${getStatusColor(sar.status)}`}>
                      {sar.status}
                    </span>
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-500">Created</label>
                  <p className="text-gray-900">{formatDateOnly(sar.created_at)}</p>
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={handleExportJSON}
                  className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
                >
                  Export JSON
                </button>
                <button
                  onClick={handleExportPDF}
                  className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
                >
                  Export PDF
                </button>
              </div>
            </div>

            {/* Editor Fields */}
            <div className="bg-white p-6 rounded-lg shadow-md space-y-4">
              <h3 className="text-lg font-semibold mb-4">Edit Narrative Sections</h3>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Executive Summary
                </label>
                <textarea
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                  rows={4}
                  className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Customer Behavior Analysis
                </label>
                <textarea
                  value={customerBehavior}
                  onChange={(e) => setCustomerBehavior(e.target.value)}
                  rows={4}
                  className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Suspicious Patterns
                </label>
                <textarea
                  value={suspiciousPattern}
                  onChange={(e) => setSuspiciousPattern(e.target.value)}
                  rows={5}
                  className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Risk Assessment
                </label>
                <textarea
                  value={riskExplanation}
                  onChange={(e) => setRiskExplanation(e.target.value)}
                  rows={6}
                  className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Transaction Timeline
                </label>
                <textarea
                  value={transactionTimeline}
                  onChange={(e) => setTransactionTimeline(e.target.value)}
                  rows={8}
                  className="w-full border border-gray-300 rounded-md p-2 font-mono text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            {/* Save Version Card */}
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold mb-4">Save New Version</h3>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Editor Name *
                  </label>
                  <input
                    type="text"
                    value={editorName}
                    onChange={(e) => setEditorName(e.target.value)}
                    placeholder="Enter your name"
                    className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Change Description (Optional)
                  </label>
                  <input
                    type="text"
                    value={changeDescription}
                    onChange={(e) => setChangeDescription(e.target.value)}
                    placeholder="Describe what you changed"
                    className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <button
                  onClick={handleSaveVersion}
                  disabled={saving || !editorName.trim()}
                  className="w-full bg-blue-600 text-white py-3 px-4 rounded-md
                    hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed
                    transition-colors font-semibold"
                >
                  {saving ? 'Saving...' : 'Save New Version'}
                </button>
              </div>
            </div>
          </div>

          {/* Sidebar - Version History */}
          <div className="lg:col-span-1">
            <VersionHistory 
              narrativeId={sarId} 
              onVersionSelect={handleVersionSelect}
            />
            
            {selectedVersion && (
              <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                <p className="text-sm text-blue-800">
                  <strong>Viewing:</strong> Version {selectedVersion.version_number}
                </p>
                <p className="text-xs text-blue-600 mt-1">
                  Click "Save New Version" to save current edits as a new version.
                </p>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
