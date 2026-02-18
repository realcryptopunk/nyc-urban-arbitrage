import {
  Property,
  PropertyDetail,
  Deal,
  Opportunity,
  Analysis,
  ProForma,
  AgentStatus,
  OverviewStats,
  MarketStats,
  HeatmapData,
  PropertyFilters,
  ApiResponse,
  PaginatedResponse,
} from './types';

const BASE = "http://localhost:8000";

class ApiClient {
  private async fetchJson<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${BASE}${endpoint}`, {
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  // Properties
  async fetchProperties(filters?: PropertyFilters): Promise<Property[]> {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (Array.isArray(value)) {
          value.forEach(v => params.append(key, v.toString()));
        } else if (value !== undefined) {
          params.set(key, value.toString());
        }
      });
    }
    
    const queryString = params.toString() ? `?${params.toString()}` : '';
    return this.fetchJson<Property[]>(`/properties${queryString}`);
  }

  async fetchProperty(bbl: string): Promise<PropertyDetail> {
    return this.fetchJson<PropertyDetail>(`/properties/${bbl}`);
  }

  async fetchHeatmapData(): Promise<HeatmapData> {
    return this.fetchJson<HeatmapData>('/properties/heatmap');
  }

  async searchProperties(query: string): Promise<Property[]> {
    return this.fetchJson<Property[]>(`/properties/search?q=${encodeURIComponent(query)}`);
  }

  // Deals
  async fetchDeals(filters?: PropertyFilters): Promise<Deal[]> {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (Array.isArray(value)) {
          value.forEach(v => params.append(key, v.toString()));
        } else if (value !== undefined) {
          params.set(key, value.toString());
        }
      });
    }
    
    const queryString = params.toString() ? `?${params.toString()}` : '';
    return this.fetchJson<Deal[]>(`/deals${queryString}`);
  }

  async fetchForeclosures(): Promise<Deal[]> {
    return this.fetchJson<Deal[]>('/deals/foreclosures');
  }

  async fetchOpportunities(): Promise<Opportunity[]> {
    return this.fetchJson<Opportunity[]>('/opportunities');
  }

  // Analysis
  async triggerAnalysis(bbl: string, strategy?: string): Promise<Analysis> {
    return this.fetchJson<Analysis>('/analysis/trigger', {
      method: 'POST',
      body: JSON.stringify({ bbl, strategy }),
    });
  }

  async fetchAnalysis(bbl: string): Promise<Analysis> {
    return this.fetchJson<Analysis>(`/analysis/${bbl}`);
  }

  async fetchProforma(bbl: string): Promise<ProForma> {
    return this.fetchJson<ProForma>(`/proforma/${bbl}`);
  }

  // Agents
  async fetchAgentStatus(): Promise<AgentStatus[]> {
    return this.fetchJson<AgentStatus[]>('/agents/status');
  }

  async startAgent(name: string): Promise<void> {
    await this.fetchJson<void>(`/agents/${name}/start`, {
      method: 'POST',
    });
  }

  async stopAgent(name: string): Promise<void> {
    await this.fetchJson<void>(`/agents/${name}/stop`, {
      method: 'POST',
    });
  }

  // Stats
  async fetchOverview(): Promise<OverviewStats> {
    return this.fetchJson<OverviewStats>('/stats/overview');
  }

  async fetchMarketStats(): Promise<MarketStats> {
    return this.fetchJson<MarketStats>('/stats/market');
  }
}

export const api = new ApiClient();