'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { TrendingUp, TrendingDown, Activity, DollarSign, PieChart } from 'lucide-react';
import { OverviewStats } from '@/lib/types';

interface MarketOverviewProps {
  stats: OverviewStats;
}

interface MetricCardProps {
  title: string;
  value: string | number;
  change?: number;
  icon: React.ReactNode;
  trend?: 'up' | 'down' | 'neutral';
  subtitle?: string;
}

function MetricCard({ title, value, change, icon, trend, subtitle }: MetricCardProps) {
  const getTrendIcon = () => {
    if (trend === 'up') return <TrendingUp className="h-4 w-4 text-emerald-400" />;
    if (trend === 'down') return <TrendingDown className="h-4 w-4 text-red-400" />;
    return null;
  };

  const formatValue = (value: string | number) => {
    if (typeof value === 'number') {
      if (value >= 1000000) {
        return `$${(value / 1000000).toFixed(1)}M`;
      } else if (value >= 1000) {
        return `${(value / 1000).toFixed(1)}K`;
      } else if (value < 1 && value > 0) {
        return `${(value * 100).toFixed(1)}%`;
      }
      return value.toLocaleString();
    }
    return value;
  };

  return (
    <Card className="bg-zinc-900/50 border-zinc-800">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-zinc-400">
          {title}
        </CardTitle>
        <div className="text-zinc-500">
          {icon}
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-mono font-bold text-white">
          {formatValue(value)}
        </div>
        {subtitle && (
          <p className="text-xs text-zinc-500 mt-1">
            {subtitle}
          </p>
        )}
        {change !== undefined && (
          <div className="flex items-center mt-1 text-xs">
            {getTrendIcon()}
            <span className={`ml-1 ${
              trend === 'up' ? 'text-emerald-400' : 
              trend === 'down' ? 'text-red-400' : 'text-zinc-500'
            }`}>
              {change > 0 ? '+' : ''}{change}%
            </span>
            <span className="text-zinc-500 ml-1">from last week</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

export function MarketOverview({ stats }: MarketOverviewProps) {
  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-5">
      <MetricCard
        title="Active Opportunities"
        value={stats.activeOpportunities}
        change={12.5}
        trend="up"
        icon={<TrendingUp className="h-4 w-4" />}
        subtitle="High-confidence deals"
      />
      
      <MetricCard
        title="Avg Cap Rate"
        value={stats.avgCapRate}
        change={-0.8}
        trend="down"
        icon={<PieChart className="h-4 w-4" />}
        subtitle="All boroughs weighted"
      />
      
      <MetricCard
        title="New Filings Today"
        value={stats.newFilingsToday}
        change={8.2}
        trend="up"
        icon={<Activity className="h-4 w-4" />}
        subtitle="Foreclosures & sales"
      />
      
      <MetricCard
        title="Pipeline Value"
        value={stats.totalPipelineValue}
        change={4.6}
        trend="up"
        icon={<DollarSign className="h-4 w-4" />}
        subtitle="Total opportunity spread"
      />
      
      <MetricCard
        title="Agent Activity"
        value={`${stats.agentJobsComplete}/${stats.agentJobsToday}`}
        trend="neutral"
        icon={<Activity className="h-4 w-4" />}
        subtitle="Jobs completed today"
      />
    </div>
  );
}