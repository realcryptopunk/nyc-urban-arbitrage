// Property Types
export interface Property {
  id: string;
  bbl: string;
  address: string;
  borough: 'Manhattan' | 'Brooklyn' | 'Queens' | 'Bronx' | 'Staten Island';
  zipcode: string;
  neighborhood: string;
  latitude: number;
  longitude: number;
  yearBuilt: number;
  totalUnits: number;
  floors: number;
  lotSize: number;
  buildingSize: number;
  zoning: string;
  farUsed: number;
  farMax: number;
  dealScore: number;
  strategy: StrategyType;
  estimatedValue: number;
  askingPrice?: number;
  spread: number;
  capRate: number;
  createdAt: string;
  updatedAt: string;
}

export interface PropertyDetail extends Property {
  description?: string;
  photos: string[];
  violations: Violation[];
  transactions: Transaction[];
  analysis?: Analysis;
  proforma?: ProForma;
}

// Strategy Types
export type StrategyType = 'BRRRR' | 'Development' | 'Distressed' | 'Value-Add' | 'Wholesale';

// Deal Types
export interface Deal extends Property {
  stage: 'Lead' | 'Analysis' | 'Due Diligence' | 'Contract' | 'Closed';
  priority: 'Low' | 'Medium' | 'High' | 'Urgent';
  assignedAgent?: string;
  notes: string[];
  lastActivity: string;
}

export interface Opportunity {
  id: string;
  property: Property;
  strategy: StrategyType;
  estimatedROI: number;
  confidence: number;
  timeline: string;
  capitalRequired: number;
  potentialProfit: number;
  risks: string[];
  nextSteps: string[];
}

// Analysis Types
export interface Analysis {
  id: string;
  bbl: string;
  strategy: StrategyType;
  score: number;
  confidence: number;
  completedAt: string;
  assumptions: Record<string, any>;
  projections: {
    purchase: number;
    rehab: number;
    arv: number;
    totalBasis: number;
    refinance: number;
    cashLeft: number;
    annualCashFlow: number;
    capRate: number;
    cocReturn: number;
    irr: number;
  };
  risks: string[];
  opportunities: string[];
}

export interface ProForma {
  id: string;
  bbl: string;
  year: number;
  income: {
    rent: number;
    otherIncome: number;
    totalIncome: number;
  };
  expenses: {
    taxes: number;
    insurance: number;
    maintenance: number;
    utilities: number;
    management: number;
    otherExpenses: number;
    totalExpenses: number;
  };
  noi: number;
  capRate: number;
  valuation: number;
}

// Violation Types
export interface Violation {
  id: string;
  violationType: string;
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
  description: string;
  issueDate: string;
  status: 'Open' | 'Closed' | 'Dismissed';
  department: 'HPD' | 'DOB' | 'FDNY' | 'DOH';
  estimatedCost?: number;
}

// Transaction Types
export interface Transaction {
  id: string;
  date: string;
  type: 'Sale' | 'Mortgage' | 'Deed' | 'Lien' | 'Lis Pendens';
  amount: number;
  parties: {
    grantor?: string;
    grantee?: string;
    lender?: string;
    borrower?: string;
  };
  recordType: string;
  documentId: string;
}

// Agent Types
export interface AgentStatus {
  name: string;
  type: 'Beagle' | 'Underwriter' | 'Specter';
  status: 'Running' | 'Stopped' | 'Error';
  lastActivity: string;
  jobsCompleted: number;
  jobsRunning: number;
  errorCount: number;
}

export interface AgentActivity {
  id: string;
  agentName: string;
  agentType: 'Beagle' | 'Underwriter' | 'Specter';
  action: string;
  description: string;
  timestamp: string;
  propertyBbl?: string;
  propertyAddress?: string;
  result?: 'Success' | 'Error' | 'Warning';
  metadata?: Record<string, any>;
}

// Stats Types
export interface OverviewStats {
  totalProperties: number;
  activeOpportunities: number;
  hotDeals: number;
  totalPipelineValue: number;
  avgCapRate: number;
  newFilingsToday: number;
  agentJobsToday: number;
  agentJobsComplete: number;
}

export interface MarketStats {
  boroughBreakdown: {
    [borough: string]: {
      properties: number;
      avgCapRate: number;
      avgPrice: number;
      opportunities: number;
    };
  };
  strategyBreakdown: {
    [strategy in StrategyType]: {
      count: number;
      avgScore: number;
      avgROI: number;
    };
  };
  monthlyTrends: {
    month: string;
    properties: number;
    deals: number;
    avgCapRate: number;
  }[];
}

// API Response Types
export interface ApiResponse<T> {
  data: T;
  success: boolean;
  message?: string;
  timestamp: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  hasNext: boolean;
}

// Filter Types
export interface PropertyFilters {
  borough?: string[];
  strategy?: StrategyType[];
  minScore?: number;
  maxScore?: number;
  minPrice?: number;
  maxPrice?: number;
  minCapRate?: number;
  maxCapRate?: number;
  zoning?: string[];
  minUnits?: number;
  maxUnits?: number;
}

// GeoJSON Types for Map
export interface PropertyFeature {
  type: 'Feature';
  geometry: {
    type: 'Point';
    coordinates: [number, number]; // [lng, lat]
  };
  properties: {
    bbl: string;
    address: string;
    borough: string;
    dealScore: number;
    strategy: StrategyType;
    estimatedValue: number;
    spread: number;
    capRate: number;
  };
}

export interface HeatmapData {
  type: 'FeatureCollection';
  features: PropertyFeature[];
}