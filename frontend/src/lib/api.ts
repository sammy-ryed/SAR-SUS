/**
 * API client for backend communication
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private async fetch<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  // Transaction endpoints
  async uploadTransactions(file: File) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${this.baseUrl}/transactions/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
  }

  async listTransactions(params: {
    page?: number;
    page_size?: number;
    account_id?: string;
    is_suspicious?: boolean;
  }) {
    const queryParams = new URLSearchParams();
    if (params.page) queryParams.append('page', params.page.toString());
    if (params.page_size) queryParams.append('page_size', params.page_size.toString());
    if (params.account_id) queryParams.append('account_id', params.account_id);
    if (params.is_suspicious !== undefined) {
      queryParams.append('is_suspicious', params.is_suspicious.toString());
    }

    return this.fetch(`/transactions/list?${queryParams}`);
  }

  async getTransaction(transactionId: string) {
    return this.fetch(`/transactions/${transactionId}`);
  }

  // Detection endpoints
  async detectSuspicious() {
    return this.fetch('/detect/suspicious', { method: 'POST' });
  }

  async getDetectionStats() {
    return this.fetch('/detect/stats');
  }

  // SAR endpoints
  async generateSAR(data: { transaction_ids: string[]; editor_name: string }) {
    return this.fetch('/sar/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async saveSAR(data: any) {
    return this.fetch('/sar/save', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async listSARs(params?: { skip?: number; limit?: number; account_id?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.skip) queryParams.append('skip', params.skip.toString());
    if (params?.limit) queryParams.append('limit', params.limit.toString());
    if (params?.account_id) queryParams.append('account_id', params.account_id);

    return this.fetch(`/sar/list?${queryParams}`);
  }

  async getSAR(sarId: number) {
    return this.fetch(`/sar/${sarId}`);
  }

  async updateSAR(sarId: number, data: any) {
    return this.fetch(`/sar/${sarId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteSAR(sarId: number) {
    return this.fetch(`/sar/${sarId}`, { method: 'DELETE' });
  }

  // Version endpoints
  async getVersions(narrativeId: number) {
    return this.fetch(`/sar/versions/${narrativeId}`);
  }

  async getVersion(versionId: number) {
    return this.fetch(`/sar/versions/version/${versionId}`);
  }

  async compareVersions(versionId1: number, versionId2: number) {
    return this.fetch(`/sar/versions/compare/${versionId1}/${versionId2}`);
  }

  // Export endpoints
  getExportJSONUrl(sarId: number): string {
    return `${this.baseUrl}/export/sar/${sarId}/json`;
  }

  getExportPDFUrl(sarId: number): string {
    return `${this.baseUrl}/export/sar/${sarId}/pdf`;
  }
}

export const apiClient = new ApiClient(API_BASE_URL);
