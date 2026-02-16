/**
 * Dashboard Page - Main landing page
 */
'use client';

import { useState } from 'react';
import Link from 'next/link';
import FileUpload from './components/FileUpload';
import TransactionTable from './components/TransactionTable';
import DetectionPanel from './components/DetectionPanel';

export default function Dashboard() {
  const [refreshKey, setRefreshKey] = useState(0);

  const handleUploadSuccess = () => {
    // Trigger refresh of transaction table
    setRefreshKey((prev) => prev + 1);
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <h1 className="text-2xl font-bold text-gray-900">
              SAR Narrative Generator
            </h1>
            <nav className="flex gap-4">
              <Link
                href="/"
                className="text-blue-600 hover:text-blue-800 font-medium"
              >
                Dashboard
              </Link>
              <Link
                href="/sar-list"
                className="text-gray-600 hover:text-gray-800 font-medium"
              >
                SAR Reports
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Bar */}
        <div className="mb-8 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Total Transactions</h3>
            <p className="mt-2 text-3xl font-semibold text-gray-900">-</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Suspicious Activities</h3>
            <p className="mt-2 text-3xl font-semibold text-red-600">-</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">SAR Reports Generated</h3>
            <p className="mt-2 text-3xl font-semibold text-blue-600">-</p>
          </div>
        </div>

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Left Column - Upload and Detection */}
          <div className="space-y-6">
            <FileUpload onUploadSuccess={handleUploadSuccess} />
            <DetectionPanel />
          </div>

          {/* Right Column - Transaction Table */}
          <div className="lg:col-span-2">
            <TransactionTable refreshTrigger={refreshKey} />
          </div>
        </div>
      </main>
    </div>
  );
}
