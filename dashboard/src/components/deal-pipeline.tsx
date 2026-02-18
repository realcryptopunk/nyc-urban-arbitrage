'use client';

import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowUpDown, Eye, TrendingUp } from 'lucide-react';
import { Deal, StrategyType } from '@/lib/types';
import { ScoreBadge } from './score-badge';
import { StrategyPill } from './strategy-pill';

interface DealPipelineProps {
  deals: Deal[];
  onPropertySelect?: (deal: Deal) => void;
}

type SortField = 'score' | 'address' | 'borough' | 'strategy' | 'price' | 'spread' | 'capRate' | 'units';
type SortDirection = 'asc' | 'desc';

export function DealPipeline({ deals, onPropertySelect }: DealPipelineProps) {
  const [sortField, setSortField] = useState<SortField>('score');
  const [sortDirection, setSortDirection] = useState<SortDirection>('desc');
  const [activeTab, setActiveTab] = useState<'all' | StrategyType>('all');

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('desc');
    }
  };

  const sortDeals = (deals: Deal[]) => {
    return [...deals].sort((a, b) => {
      let aValue: any, bValue: any;

      switch (sortField) {
        case 'score':
          aValue = a.dealScore;
          bValue = b.dealScore;
          break;
        case 'address':
          aValue = a.address;
          bValue = b.address;
          break;
        case 'borough':
          aValue = a.borough;
          bValue = b.borough;
          break;
        case 'strategy':
          aValue = a.strategy;
          bValue = b.strategy;
          break;
        case 'price':
          aValue = a.askingPrice || a.estimatedValue;
          bValue = b.askingPrice || b.estimatedValue;
          break;
        case 'spread':
          aValue = a.spread;
          bValue = b.spread;
          break;
        case 'capRate':
          aValue = a.capRate;
          bValue = b.capRate;
          break;
        case 'units':
          aValue = a.totalUnits;
          bValue = b.totalUnits;
          break;
        default:
          return 0;
      }

      if (typeof aValue === 'string' && typeof bValue === 'string') {
        return sortDirection === 'asc' 
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      return sortDirection === 'asc' ? aValue - bValue : bValue - aValue;
    });
  };

  const filterDeals = (deals: Deal[], strategy: 'all' | StrategyType) => {
    if (strategy === 'all') return deals;
    return deals.filter(deal => deal.strategy === strategy);
  };

  const getStageBadge = (stage: Deal['stage']) => {
    const stageColors = {
      'Lead': 'bg-zinc-600 text-zinc-300',
      'Analysis': 'bg-yellow-600 text-yellow-100',
      'Due Diligence': 'bg-blue-600 text-blue-100',
      'Contract': 'bg-orange-600 text-orange-100',
      'Closed': 'bg-emerald-600 text-emerald-100',
    };

    return (
      <Badge className={`text-xs ${stageColors[stage]}`}>
        {stage}
      </Badge>
    );
  };

  const getPriorityBadge = (priority: Deal['priority']) => {
    const priorityColors = {
      'Low': 'bg-zinc-600 text-zinc-300',
      'Medium': 'bg-yellow-600 text-yellow-100',
      'High': 'bg-orange-600 text-orange-100',
      'Urgent': 'bg-red-600 text-red-100',
    };

    return (
      <Badge className={`text-xs ${priorityColors[priority]}`}>
        {priority}
      </Badge>
    );
  };

  const SortableHeader = ({ field, children }: { field: SortField; children: React.ReactNode }) => (
    <TableHead 
      className="cursor-pointer hover:bg-zinc-800/50 select-none"
      onClick={() => handleSort(field)}
    >
      <div className="flex items-center space-x-1">
        <span>{children}</span>
        <ArrowUpDown className="h-3 w-3" />
      </div>
    </TableHead>
  );

  const strategies: StrategyType[] = ['BRRRR', 'Development', 'Distressed', 'Value-Add', 'Wholesale'];
  const filteredDeals = filterDeals(deals, activeTab);
  const sortedDeals = sortDeals(filteredDeals);

  const getTabCount = (strategy: 'all' | StrategyType) => {
    if (strategy === 'all') return deals.length;
    return deals.filter(deal => deal.strategy === strategy).length;
  };

  return (
    <Card className="bg-zinc-900/50 border-zinc-800">
      <CardHeader>
        <CardTitle className="text-lg font-semibold text-white flex items-center gap-2">
          <TrendingUp className="h-5 w-5" />
          Deal Pipeline
        </CardTitle>
      </CardHeader>

      <CardContent className="p-0">
        <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as 'all' | StrategyType)}>
          <TabsList className="grid w-full grid-cols-6 bg-zinc-800/50">
            <TabsTrigger value="all" className="text-xs">
              All ({getTabCount('all')})
            </TabsTrigger>
            {strategies.map(strategy => (
              <TabsTrigger key={strategy} value={strategy} className="text-xs">
                {strategy} ({getTabCount(strategy)})
              </TabsTrigger>
            ))}
          </TabsList>

          <TabsContent value={activeTab} className="mt-0">
            <div className="max-h-96 overflow-auto">
              <Table>
                <TableHeader className="sticky top-0 bg-zinc-900">
                  <TableRow>
                    <SortableHeader field="score">Score</SortableHeader>
                    <SortableHeader field="address">Address</SortableHeader>
                    <SortableHeader field="borough">Borough</SortableHeader>
                    <SortableHeader field="strategy">Strategy</SortableHeader>
                    <TableHead>Stage</TableHead>
                    <TableHead>Priority</TableHead>
                    <SortableHeader field="price">Price</SortableHeader>
                    <SortableHeader field="spread">Spread</SortableHeader>
                    <SortableHeader field="capRate">Cap Rate</SortableHeader>
                    <SortableHeader field="units">Units</SortableHeader>
                    <TableHead className="w-16">Action</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {sortedDeals.map((deal) => (
                    <TableRow 
                      key={deal.id}
                      className="hover:bg-zinc-800/30 cursor-pointer"
                      onClick={() => onPropertySelect?.(deal)}
                    >
                      <TableCell>
                        <ScoreBadge score={deal.dealScore} />
                      </TableCell>
                      <TableCell className="font-medium max-w-48 truncate">
                        {deal.address}
                      </TableCell>
                      <TableCell>
                        <Badge variant="secondary" className="text-xs">
                          {deal.borough}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <StrategyPill strategy={deal.strategy} />
                      </TableCell>
                      <TableCell>
                        {getStageBadge(deal.stage)}
                      </TableCell>
                      <TableCell>
                        {getPriorityBadge(deal.priority)}
                      </TableCell>
                      <TableCell className="font-mono text-sm">
                        ${((deal.askingPrice || deal.estimatedValue) / 1000).toFixed(0)}K
                      </TableCell>
                      <TableCell className="font-mono text-sm text-emerald-400">
                        +${(deal.spread / 1000).toFixed(0)}K
                      </TableCell>
                      <TableCell className="font-mono text-sm">
                        {(deal.capRate * 100).toFixed(1)}%
                      </TableCell>
                      <TableCell className="font-mono text-sm">
                        {deal.totalUnits}
                      </TableCell>
                      <TableCell>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-8 w-8 p-0"
                          onClick={(e) => {
                            e.stopPropagation();
                            onPropertySelect?.(deal);
                          }}
                        >
                          <Eye className="h-4 w-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}