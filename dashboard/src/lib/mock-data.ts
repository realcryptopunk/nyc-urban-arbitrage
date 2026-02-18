import { 
  Property, 
  Deal, 
  Opportunity, 
  Analysis, 
  AgentStatus, 
  OverviewStats, 
  MarketStats, 
  AgentActivity,
  HeatmapData,
  StrategyType,
  Violation,
  Transaction 
} from './types';

const boroughs: Array<'Manhattan' | 'Brooklyn' | 'Queens' | 'Bronx' | 'Staten Island'> = [
  'Manhattan', 'Brooklyn', 'Queens', 'Bronx', 'Staten Island'
];

const strategies: StrategyType[] = ['BRRRR', 'Development', 'Distressed', 'Value-Add', 'Wholesale'];

const neighborhoods = {
  'Manhattan': ['Lower East Side', 'Chelsea', 'SoHo', 'Tribeca', 'East Village', 'West Village'],
  'Brooklyn': ['Williamsburg', 'Park Slope', 'Crown Heights', 'Bushwick', 'Red Hook', 'DUMBO'],
  'Queens': ['Long Island City', 'Astoria', 'Jackson Heights', 'Flushing', 'Forest Hills', 'Ridgewood'],
  'Bronx': ['Mott Haven', 'South Bronx', 'Fordham', 'High Bridge', 'Concourse', 'Hunts Point'],
  'Staten Island': ['St. George', 'Stapleton', 'New Brighton', 'Port Richmond', 'Great Kills', 'Tottenville']
};

// Generate realistic NYC coordinates
const getCoordinates = (borough: string): [number, number] => {
  const coords: Record<string, [number, number]> = {
    'Manhattan': [-73.9442, 40.7831 + (Math.random() - 0.5) * 0.05],
    'Brooklyn': [-73.9442 + (Math.random() - 0.5) * 0.1, 40.6782 + (Math.random() - 0.5) * 0.1],
    'Queens': [-73.7949 + (Math.random() - 0.5) * 0.15, 40.7282 + (Math.random() - 0.5) * 0.1],
    'Bronx': [-73.8648 + (Math.random() - 0.5) * 0.1, 40.8448 + (Math.random() - 0.5) * 0.1],
    'Staten Island': [-74.1502 + (Math.random() - 0.5) * 0.1, 40.5795 + (Math.random() - 0.5) * 0.08]
  };
  return coords[borough] || coords['Manhattan'];
};

// Generate mock properties
export const mockProperties: Property[] = Array.from({ length: 25 }, (_, i) => {
  const borough = boroughs[i % boroughs.length];
  const strategy = strategies[i % strategies.length];
  const neighborhood = neighborhoods[borough][i % neighborhoods[borough].length];
  const [longitude, latitude] = getCoordinates(borough);
  const dealScore = Math.floor(Math.random() * 100);
  const estimatedValue = Math.floor(Math.random() * 2000000) + 500000;
  const askingPrice = estimatedValue * (0.8 + Math.random() * 0.4);
  
  return {
    id: `prop-${i + 1}`,
    bbl: `${i + 1}${String(Math.floor(Math.random() * 999)).padStart(3, '0')}${String(Math.floor(Math.random() * 9999)).padStart(4, '0')}`,
    address: `${Math.floor(Math.random() * 999) + 1} ${['Main St', 'Broadway', 'Park Ave', 'Oak St', 'Elm Ave', 'Cedar Rd'][i % 6]}`,
    borough,
    zipcode: `${10000 + Math.floor(Math.random() * 999)}`,
    neighborhood,
    latitude,
    longitude,
    yearBuilt: 1920 + Math.floor(Math.random() * 100),
    totalUnits: Math.floor(Math.random() * 20) + 4,
    floors: Math.floor(Math.random() * 8) + 3,
    lotSize: Math.floor(Math.random() * 5000) + 2000,
    buildingSize: Math.floor(Math.random() * 10000) + 3000,
    zoning: ['R6A', 'R7A', 'C1-5', 'M1-1', 'R8A'][i % 5],
    farUsed: 2.5 + Math.random() * 5,
    farMax: 5 + Math.random() * 7,
    dealScore,
    strategy,
    estimatedValue,
    askingPrice,
    spread: estimatedValue - askingPrice,
    capRate: 0.04 + Math.random() * 0.06,
    createdAt: new Date(Date.now() - Math.random() * 30 * 24 * 60 * 60 * 1000).toISOString(),
    updatedAt: new Date().toISOString(),
  };
});

// Generate mock deals
export const mockDeals: Deal[] = mockProperties.slice(0, 15).map((property, i) => ({
  ...property,
  stage: ['Lead', 'Analysis', 'Due Diligence', 'Contract', 'Closed'][i % 5] as any,
  priority: ['Low', 'Medium', 'High', 'Urgent'][i % 4] as any,
  assignedAgent: ['Beagle', 'Underwriter', 'Specter'][i % 3],
  notes: [
    'Initial screening completed',
    'Requires further analysis',
    'High potential deal',
    'Risk assessment needed'
  ].slice(0, Math.floor(Math.random() * 4) + 1),
  lastActivity: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000).toISOString(),
}));

// Generate mock opportunities
export const mockOpportunities: Opportunity[] = mockProperties.slice(0, 10).map((property, i) => ({
  id: `opp-${i + 1}`,
  property,
  strategy: property.strategy,
  estimatedROI: 0.15 + Math.random() * 0.35,
  confidence: 0.6 + Math.random() * 0.4,
  timeline: ['3-6 months', '6-12 months', '12-18 months'][i % 3],
  capitalRequired: Math.floor(Math.random() * 1000000) + 200000,
  potentialProfit: Math.floor(Math.random() * 500000) + 100000,
  risks: [
    'Market volatility',
    'Construction delays',
    'Financing challenges',
    'Regulatory changes'
  ].slice(0, Math.floor(Math.random() * 3) + 1),
  nextSteps: [
    'Complete due diligence',
    'Secure financing',
    'Submit LOI',
    'Schedule inspection'
  ].slice(0, Math.floor(Math.random() * 3) + 1),
}));

// Generate mock agent status
export const mockAgentStatus: AgentStatus[] = [
  {
    name: 'Beagle',
    type: 'Beagle',
    status: 'Running',
    lastActivity: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
    jobsCompleted: 47,
    jobsRunning: 3,
    errorCount: 1,
  },
  {
    name: 'Underwriter',
    type: 'Underwriter',
    status: 'Running',
    lastActivity: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
    jobsCompleted: 23,
    jobsRunning: 1,
    errorCount: 0,
  },
  {
    name: 'Specter',
    type: 'Specter',
    status: 'Error',
    lastActivity: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
    jobsCompleted: 18,
    jobsRunning: 0,
    errorCount: 3,
  },
];

// Generate mock agent activity
export const mockAgentActivity: AgentActivity[] = Array.from({ length: 20 }, (_, i) => ({
  id: `activity-${i + 1}`,
  agentName: mockAgentStatus[i % 3].name,
  agentType: mockAgentStatus[i % 3].type,
  action: [
    'Property Discovery',
    'Market Analysis',
    'Due Diligence',
    'Condition Assessment',
    'Valuation Update'
  ][i % 5],
  description: [
    'Found 3 new foreclosure filings in Brooklyn',
    'Completed analysis: 123 Main St (Score: 87)',
    'Graded 456 Oak Ave: Condition C (Cosmetic)',
    'Updated valuation for Queens property',
    'Identified development opportunity in Manhattan'
  ][i % 5],
  timestamp: new Date(Date.now() - Math.random() * 24 * 60 * 60 * 1000).toISOString(),
  propertyBbl: i % 3 === 0 ? mockProperties[i % mockProperties.length].bbl : undefined,
  propertyAddress: i % 3 === 0 ? mockProperties[i % mockProperties.length].address : undefined,
  result: ['Success', 'Success', 'Success', 'Warning', 'Error'][i % 5] as any,
  metadata: {
    duration: Math.floor(Math.random() * 3600) + 300,
    itemsProcessed: Math.floor(Math.random() * 50) + 1,
  },
}));

// Generate mock overview stats
export const mockOverviewStats: OverviewStats = {
  totalProperties: 2847,
  activeOpportunities: 156,
  hotDeals: 23,
  totalPipelineValue: 47500000,
  avgCapRate: 0.067,
  newFilingsToday: 12,
  agentJobsToday: 38,
  agentJobsComplete: 35,
};

// Generate mock market stats
export const mockMarketStats: MarketStats = {
  boroughBreakdown: {
    'Manhattan': { properties: 524, avgCapRate: 0.045, avgPrice: 1250000, opportunities: 23 },
    'Brooklyn': { properties: 892, avgCapRate: 0.072, avgPrice: 750000, opportunities: 67 },
    'Queens': { properties: 743, avgCapRate: 0.068, avgPrice: 650000, opportunities: 45 },
    'Bronx': { properties: 456, avgCapRate: 0.085, avgPrice: 450000, opportunities: 34 },
    'Staten Island': { properties: 232, avgCapRate: 0.078, avgPrice: 550000, opportunities: 12 },
  },
  strategyBreakdown: {
    'BRRRR': { count: 67, avgScore: 74, avgROI: 0.23 },
    'Development': { count: 34, avgScore: 82, avgROI: 0.45 },
    'Distressed': { count: 89, avgScore: 69, avgROI: 0.18 },
    'Value-Add': { count: 56, avgScore: 71, avgROI: 0.28 },
    'Wholesale': { count: 23, avgScore: 65, avgROI: 0.12 },
  },
  monthlyTrends: Array.from({ length: 12 }, (_, i) => ({
    month: new Date(2024, i, 1).toLocaleDateString('en-US', { month: 'short', year: 'numeric' }),
    properties: Math.floor(Math.random() * 100) + 150,
    deals: Math.floor(Math.random() * 30) + 10,
    avgCapRate: 0.05 + Math.random() * 0.03,
  })),
};

// Generate mock heatmap data
export const mockHeatmapData: HeatmapData = {
  type: 'FeatureCollection',
  features: mockProperties.map(property => ({
    type: 'Feature' as const,
    geometry: {
      type: 'Point' as const,
      coordinates: [property.longitude, property.latitude],
    },
    properties: {
      bbl: property.bbl,
      address: property.address,
      borough: property.borough,
      dealScore: property.dealScore,
      strategy: property.strategy,
      estimatedValue: property.estimatedValue,
      spread: property.spread,
      capRate: property.capRate,
    },
  })),
};

// Mock violations
export const mockViolations: Violation[] = [
  {
    id: 'vio-1',
    violationType: 'Paint - Peeling',
    severity: 'Medium',
    description: 'Peeling paint in apartment 3A',
    issueDate: '2024-01-15',
    status: 'Open',
    department: 'HPD',
    estimatedCost: 2500,
  },
  {
    id: 'vio-2',
    violationType: 'Plumbing - Leak',
    severity: 'High',
    description: 'Water leak in basement',
    issueDate: '2024-02-01',
    status: 'Open',
    department: 'HPD',
    estimatedCost: 8500,
  },
];

// Mock transactions
export const mockTransactions: Transaction[] = [
  {
    id: 'txn-1',
    date: '2023-06-15',
    type: 'Sale',
    amount: 850000,
    parties: {
      grantor: 'Smith, John',
      grantee: 'Johnson, Mary',
    },
    recordType: 'Deed',
    documentId: 'FT_2023_12345',
  },
  {
    id: 'txn-2',
    date: '2023-06-20',
    type: 'Mortgage',
    amount: 680000,
    parties: {
      borrower: 'Johnson, Mary',
      lender: 'Wells Fargo Bank',
    },
    recordType: 'Mortgage',
    documentId: 'FT_2023_12346',
  },
];

// API fallback function for development
export const getMockData = <T>(endpoint: string): Promise<T> => {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      try {
        if (endpoint.includes('/properties/heatmap')) {
          resolve(mockHeatmapData as T);
        } else if (endpoint.includes('/properties/')) {
          const bbl = endpoint.split('/').pop();
          const property = mockProperties.find(p => p.bbl === bbl);
          if (property) {
            resolve({
              ...property,
              violations: mockViolations,
              transactions: mockTransactions,
              photos: ['/api/placeholder/400/300'],
            } as T);
          } else {
            reject(new Error('Property not found'));
          }
        } else if (endpoint.includes('/properties')) {
          resolve(mockProperties as T);
        } else if (endpoint.includes('/deals')) {
          resolve(mockDeals as T);
        } else if (endpoint.includes('/opportunities')) {
          resolve(mockOpportunities as T);
        } else if (endpoint.includes('/agents/status')) {
          resolve(mockAgentStatus as T);
        } else if (endpoint.includes('/stats/overview')) {
          resolve(mockOverviewStats as T);
        } else if (endpoint.includes('/stats/market')) {
          resolve(mockMarketStats as T);
        } else {
          reject(new Error('Mock endpoint not found'));
        }
      } catch (error) {
        reject(error);
      }
    }, Math.random() * 1000 + 200); // Simulate network delay
  });
};