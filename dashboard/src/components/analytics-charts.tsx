'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  BarChart, 
  Bar, 
  LineChart, 
  Line, 
  FunnelChart,
  Funnel,
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { BarChart3, TrendingUp, Filter, Zap } from 'lucide-react';
import { MarketStats } from '@/lib/types';

interface AnalyticsChartsProps {
  marketStats: MarketStats;
}

export function AnalyticsCharts({ marketStats }: AnalyticsChartsProps) {
  // Transform borough data for charts
  const boroughData = Object.entries(marketStats.boroughBreakdown).map(([borough, data]) => ({
    borough: borough.replace(' Island', ''), // Shorten Staten Island
    properties: data.properties,
    opportunities: data.opportunities,
    avgCapRate: (data.avgCapRate * 100).toFixed(1),
    avgPrice: data.avgPrice / 1000, // Convert to thousands
  }));

  // Transform strategy data for charts
  const strategyData = Object.entries(marketStats.strategyBreakdown).map(([strategy, data]) => ({
    strategy,
    count: data.count,
    avgScore: data.avgScore,
    avgROI: (data.avgROI * 100).toFixed(1),
  }));

  // Pipeline funnel data (mock data for visualization)
  const funnelData = [
    { name: 'Leads', value: 2847, fill: '#4f46e5' },
    { name: 'Analysis', value: 892, fill: '#7c3aed' },
    { name: 'Due Diligence', value: 234, fill: '#c026d3' },
    { name: 'Contract', value: 67, fill: '#e11d48' },
    { name: 'Closed', value: 23, fill: '#059669' },
  ];

  // Agent performance data (mock)
  const agentPerformanceData = [
    { agent: 'Beagle', jobsPerHour: 12.5, successRate: 94.2, errors: 2 },
    { agent: 'Underwriter', jobsPerHour: 8.3, successRate: 98.1, errors: 1 },
    { agent: 'Specter', jobsPerHour: 6.7, successRate: 87.4, errors: 8 },
  ];

  // Color scheme for strategies
  const strategyColors = {
    'BRRRR': '#10b981',
    'Development': '#3b82f6',
    'Distressed': '#ef4444',
    'Value-Add': '#f59e0b',
    'Wholesale': '#8b5cf6',
  };

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-zinc-900 border border-zinc-700 rounded-lg p-3 shadow-lg">
          <p className="font-medium text-white">{label}</p>
          {payload.map((pld: any, index: number) => (
            <p key={index} style={{ color: pld.color }} className="text-sm">
              {pld.dataKey}: {pld.value}
              {pld.dataKey.includes('Rate') || pld.dataKey.includes('ROI') ? '%' : ''}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="bg-zinc-900/50 border-zinc-800">
      <CardHeader>
        <CardTitle className="text-lg font-semibold text-white flex items-center gap-2">
          <BarChart3 className="h-5 w-5" />
          Analytics Dashboard
        </CardTitle>
      </CardHeader>

      <CardContent className="p-0">
        <Tabs defaultValue="distribution" className="w-full">
          <TabsList className="grid w-full grid-cols-4 bg-zinc-800/50">
            <TabsTrigger value="distribution" className="text-xs">
              <BarChart3 className="h-4 w-4 mr-1" />
              Deal Distribution
            </TabsTrigger>
            <TabsTrigger value="trends" className="text-xs">
              <TrendingUp className="h-4 w-4 mr-1" />
              Cap Rate Trends
            </TabsTrigger>
            <TabsTrigger value="funnel" className="text-xs">
              <Filter className="h-4 w-4 mr-1" />
              Pipeline Funnel
            </TabsTrigger>
            <TabsTrigger value="agents" className="text-xs">
              <Zap className="h-4 w-4 mr-1" />
              Agent Performance
            </TabsTrigger>
          </TabsList>

          <TabsContent value="distribution" className="mt-4 px-6 pb-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Borough Distribution */}
              <div>
                <h3 className="text-sm font-medium text-white mb-4">Properties by Borough × Strategy</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={boroughData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis 
                      dataKey="borough" 
                      tick={{ fill: '#9ca3af', fontSize: 12 }}
                      axisLine={{ stroke: '#4b5563' }}
                    />
                    <YAxis 
                      tick={{ fill: '#9ca3af', fontSize: 12 }}
                      axisLine={{ stroke: '#4b5563' }}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="properties" fill="#3b82f6" name="Properties" />
                    <Bar dataKey="opportunities" fill="#10b981" name="Opportunities" />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              {/* Strategy Breakdown */}
              <div>
                <h3 className="text-sm font-medium text-white mb-4">Strategy Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={strategyData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={120}
                      dataKey="count"
                      label={(entry: any) => `${entry.strategy}: ${entry.count}`}
                    >
                      {strategyData.map((entry, index) => (
                        <Cell 
                          key={`cell-${index}`} 
                          fill={strategyColors[entry.strategy as keyof typeof strategyColors]} 
                        />
                      ))}
                    </Pie>
                    <Tooltip content={<CustomTooltip />} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="trends" className="mt-4 px-6 pb-6">
            <h3 className="text-sm font-medium text-white mb-4">Cap Rate Trends Over Time</h3>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={marketStats.monthlyTrends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis 
                  dataKey="month" 
                  tick={{ fill: '#9ca3af', fontSize: 12 }}
                  axisLine={{ stroke: '#4b5563' }}
                />
                <YAxis 
                  tick={{ fill: '#9ca3af', fontSize: 12 }}
                  axisLine={{ stroke: '#4b5563' }}
                  domain={['dataMin - 0.01', 'dataMax + 0.01']}
                  tickFormatter={(value) => `${(value * 100).toFixed(1)}%`}
                />
                <Tooltip 
                  content={<CustomTooltip />}
                  formatter={(value: any) => [`${(value * 100).toFixed(1)}%`, 'Cap Rate']}
                />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="avgCapRate" 
                  stroke="#10b981" 
                  strokeWidth={3}
                  dot={{ fill: '#10b981', strokeWidth: 2, r: 4 }}
                  name="Avg Cap Rate"
                />
              </LineChart>
            </ResponsiveContainer>
          </TabsContent>

          <TabsContent value="funnel" className="mt-4 px-6 pb-6">
            <h3 className="text-sm font-medium text-white mb-4">Deal Pipeline Funnel</h3>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={funnelData} layout="horizontal">
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis 
                    type="number"
                    tick={{ fill: '#9ca3af', fontSize: 12 }}
                    axisLine={{ stroke: '#4b5563' }}
                  />
                  <YAxis 
                    type="category"
                    dataKey="name"
                    tick={{ fill: '#9ca3af', fontSize: 12 }}
                    axisLine={{ stroke: '#4b5563' }}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar dataKey="value" fill="#3b82f6" />
                </BarChart>
              </ResponsiveContainer>

              <div className="space-y-4">
                {funnelData.map((stage, index) => {
                  const conversionRate = index > 0 
                    ? ((stage.value / funnelData[index - 1].value) * 100).toFixed(1)
                    : '100.0';
                  
                  return (
                    <div key={stage.name} className="flex items-center justify-between p-3 rounded-lg bg-zinc-800/30">
                      <div className="flex items-center space-x-3">
                        <div 
                          className="w-4 h-4 rounded-full"
                          style={{ backgroundColor: stage.fill }}
                        />
                        <span className="text-white font-medium">{stage.name}</span>
                      </div>
                      <div className="text-right">
                        <div className="text-white font-mono">{stage.value.toLocaleString()}</div>
                        <div className="text-xs text-zinc-400">{conversionRate}%</div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </TabsContent>

          <TabsContent value="agents" className="mt-4 px-6 pb-6">
            <h3 className="text-sm font-medium text-white mb-4">Agent Performance Metrics</h3>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={agentPerformanceData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis 
                    dataKey="agent" 
                    tick={{ fill: '#9ca3af', fontSize: 12 }}
                    axisLine={{ stroke: '#4b5563' }}
                  />
                  <YAxis 
                    tick={{ fill: '#9ca3af', fontSize: 12 }}
                    axisLine={{ stroke: '#4b5563' }}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Bar dataKey="jobsPerHour" fill="#3b82f6" name="Jobs/Hour" />
                  <Bar dataKey="successRate" fill="#10b981" name="Success Rate %" />
                </BarChart>
              </ResponsiveContainer>

              <div className="space-y-4">
                {agentPerformanceData.map((agent) => (
                  <div key={agent.agent} className="p-4 rounded-lg bg-zinc-800/30">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-white">{agent.agent}</h4>
                      <div className="flex items-center space-x-2">
                        {agent.agent === 'Beagle' && '🐕'}
                        {agent.agent === 'Underwriter' && '📊'}
                        {agent.agent === 'Specter' && '🔍'}
                      </div>
                    </div>
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div>
                        <div className="text-zinc-400">Jobs/Hour</div>
                        <div className="font-mono text-white">{agent.jobsPerHour}</div>
                      </div>
                      <div>
                        <div className="text-zinc-400">Success Rate</div>
                        <div className="font-mono text-emerald-400">{agent.successRate}%</div>
                      </div>
                      <div>
                        <div className="text-zinc-400">Errors</div>
                        <div className={`font-mono ${agent.errors > 5 ? 'text-red-400' : 'text-white'}`}>
                          {agent.errors}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}