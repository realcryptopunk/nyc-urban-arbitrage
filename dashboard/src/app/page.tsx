'use client';

import { useState, useEffect } from 'react';
import { Header } from '@/components/header';
import { MarketOverview } from '@/components/market-overview';
import { DealMap } from '@/components/deal-map';
import { DealPipeline } from '@/components/deal-pipeline';
import { ActivityFeed } from '@/components/activity-feed';
import { AnalyticsCharts } from '@/components/analytics-charts';
import { PropertyDetail } from '@/components/property-detail';
import { 
  mockProperties, 
  mockDeals, 
  mockOverviewStats, 
  mockMarketStats, 
  mockHeatmapData,
  mockAgentActivity 
} from '@/lib/mock-data';
import { Deal, PropertyFeature } from '@/lib/types';
import { toast } from 'sonner';

export default function Home() {
  const [selectedProperty, setSelectedProperty] = useState<Deal | PropertyFeature['properties'] | null>(null);
  const [isPropertyDetailOpen, setIsPropertyDetailOpen] = useState(false);

  const handlePropertySelect = (property: Deal | PropertyFeature['properties']) => {
    setSelectedProperty(property);
    setIsPropertyDetailOpen(true);
    toast.info(`Selected: ${property.address}`);
  };

  const handlePropertyDetailClose = () => {
    setIsPropertyDetailOpen(false);
    setSelectedProperty(null);
  };

  useEffect(() => {
    // Initial load notification
    toast.success('Dashboard loaded successfully');
  }, []);

  return (
    <div className="min-h-screen bg-zinc-950">
      {/* Header */}
      <Header 
        totalProperties={mockOverviewStats.totalProperties}
        activeOpportunities={mockOverviewStats.activeOpportunities}
        hotDeals={mockOverviewStats.hotDeals}
      />

      <main className="container mx-auto px-6 py-6 space-y-6">
        {/* Row 1: Market Overview Cards */}
        <MarketOverview stats={mockOverviewStats} />

        {/* Row 2: Deal Map (Hero Section) */}
        <div className="h-[600px]">
          <DealMap 
            heatmapData={mockHeatmapData}
            onPropertySelect={handlePropertySelect}
          />
        </div>

        {/* Row 3: Deal Pipeline + Activity Feed */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <DealPipeline 
              deals={mockDeals}
              onPropertySelect={handlePropertySelect}
            />
          </div>
          <div className="lg:col-span-1">
            <ActivityFeed activities={mockAgentActivity} />
          </div>
        </div>

        {/* Row 4: Analytics Dashboard */}
        <AnalyticsCharts marketStats={mockMarketStats} />

        {/* Property Detail Modal */}
        <PropertyDetail
          isOpen={isPropertyDetailOpen}
          onClose={handlePropertyDetailClose}
          property={selectedProperty}
        />
      </main>
    </div>
  );
}