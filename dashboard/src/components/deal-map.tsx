'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Map, List, Filter } from 'lucide-react';
import { HeatmapData, StrategyType, PropertyFeature } from '@/lib/types';
import { ScoreBadge } from './score-badge';
import { StrategyPill } from './strategy-pill';

// For now, we'll use a placeholder map that shows properties in a table format
// This can be easily swapped for a real Mapbox component later

interface DealMapProps {
  heatmapData: HeatmapData;
  onPropertySelect?: (property: PropertyFeature['properties']) => void;
}

interface MapFilters {
  borough: string[];
  strategy: StrategyType[];
  minScore: number;
}

function PlaceholderMap({ properties, onPropertySelect, filters }: {
  properties: PropertyFeature[];
  onPropertySelect?: (property: PropertyFeature['properties']) => void;
  filters: MapFilters;
}) {
  const filteredProperties = properties.filter(property => {
    const { borough, strategy, dealScore } = property.properties;
    
    if (filters.borough.length > 0 && !filters.borough.includes(borough)) {
      return false;
    }
    
    if (filters.strategy.length > 0 && !filters.strategy.includes(strategy)) {
      return false;
    }
    
    if (dealScore < filters.minScore) {
      return false;
    }
    
    return true;
  });

  // Group properties by neighborhood for better display
  const groupedByBorough = filteredProperties.reduce((acc, property) => {
    const borough = property.properties.borough;
    if (!acc[borough]) acc[borough] = [];
    acc[borough].push(property);
    return acc;
  }, {} as Record<string, PropertyFeature[]>);

  return (
    <div className="h-full overflow-auto">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead className="w-12">Score</TableHead>
            <TableHead>Address</TableHead>
            <TableHead>Borough</TableHead>
            <TableHead className="w-24">Strategy</TableHead>
            <TableHead className="text-right">Value</TableHead>
            <TableHead className="text-right">Spread</TableHead>
            <TableHead className="text-right">Cap Rate</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {filteredProperties
            .sort((a, b) => b.properties.dealScore - a.properties.dealScore)
            .slice(0, 20) // Show top 20 for performance
            .map((property, index) => (
            <TableRow 
              key={property.properties.bbl}
              className="cursor-pointer hover:bg-zinc-800/50"
              onClick={() => onPropertySelect?.(property.properties)}
            >
              <TableCell>
                <ScoreBadge score={property.properties.dealScore} />
              </TableCell>
              <TableCell className="font-medium">
                {property.properties.address}
              </TableCell>
              <TableCell>
                <Badge variant="secondary" className="text-xs">
                  {property.properties.borough}
                </Badge>
              </TableCell>
              <TableCell>
                <StrategyPill strategy={property.properties.strategy} />
              </TableCell>
              <TableCell className="text-right font-mono">
                ${(property.properties.estimatedValue / 1000).toFixed(0)}K
              </TableCell>
              <TableCell className="text-right font-mono text-emerald-400">
                ${(property.properties.spread / 1000).toFixed(0)}K
              </TableCell>
              <TableCell className="text-right font-mono">
                {(property.properties.capRate * 100).toFixed(1)}%
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

export function DealMap({ heatmapData, onPropertySelect }: DealMapProps) {
  const [viewMode, setViewMode] = useState<'map' | 'table'>('table');
  const [filters, setFilters] = useState<MapFilters>({
    borough: [],
    strategy: [],
    minScore: 0,
  });

  const boroughs = ['Manhattan', 'Brooklyn', 'Queens', 'Bronx', 'Staten Island'];
  const strategies: StrategyType[] = ['BRRRR', 'Development', 'Distressed', 'Value-Add', 'Wholesale'];

  const toggleBoroughFilter = (borough: string) => {
    setFilters(prev => ({
      ...prev,
      borough: prev.borough.includes(borough)
        ? prev.borough.filter(b => b !== borough)
        : [...prev.borough, borough]
    }));
  };

  const toggleStrategyFilter = (strategy: StrategyType) => {
    setFilters(prev => ({
      ...prev,
      strategy: prev.strategy.includes(strategy)
        ? prev.strategy.filter(s => s !== strategy)
        : [...prev.strategy, strategy]
    }));
  };

  return (
    <Card className="bg-zinc-900/50 border-zinc-800">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg font-semibold text-white flex items-center gap-2">
            <Map className="h-5 w-5" />
            NYC Deal Heatmap
          </CardTitle>
          
          <div className="flex items-center gap-2">
            <Button
              variant={viewMode === 'map' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setViewMode('map')}
              disabled // Disabled until real map is implemented
              className="text-xs"
            >
              <Map className="h-4 w-4 mr-1" />
              Map
            </Button>
            <Button
              variant={viewMode === 'table' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setViewMode('table')}
              className="text-xs"
            >
              <List className="h-4 w-4 mr-1" />
              List
            </Button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-2 pt-2">
          <div className="flex items-center gap-1">
            <Filter className="h-4 w-4 text-zinc-500" />
            <span className="text-sm text-zinc-500">Borough:</span>
            {boroughs.map(borough => (
              <Button
                key={borough}
                variant={filters.borough.includes(borough) ? 'default' : 'ghost'}
                size="sm"
                className="h-6 px-2 text-xs"
                onClick={() => toggleBoroughFilter(borough)}
              >
                {borough}
              </Button>
            ))}
          </div>
          
          <div className="flex items-center gap-1">
            <span className="text-sm text-zinc-500">Strategy:</span>
            {strategies.map(strategy => (
              <Button
                key={strategy}
                variant={filters.strategy.includes(strategy) ? 'default' : 'ghost'}
                size="sm"
                className="h-6 px-2 text-xs"
                onClick={() => toggleStrategyFilter(strategy)}
              >
                {strategy}
              </Button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <span className="text-sm text-zinc-500">Min Score:</span>
            <input
              type="range"
              min="0"
              max="100"
              value={filters.minScore}
              onChange={(e) => setFilters(prev => ({ ...prev, minScore: Number(e.target.value) }))}
              className="w-20"
            />
            <span className="text-sm font-mono text-white w-8">{filters.minScore}</span>
          </div>
        </div>
      </CardHeader>

      <CardContent className="p-0">
        <div className="h-96">
          {viewMode === 'map' ? (
            <div className="flex items-center justify-center h-full bg-zinc-800/30 rounded-lg m-4">
              <div className="text-center">
                <Map className="h-12 w-12 text-zinc-600 mx-auto mb-2" />
                <p className="text-zinc-500">Mapbox integration coming soon</p>
                <p className="text-xs text-zinc-600">Use List view for now</p>
              </div>
            </div>
          ) : (
            <PlaceholderMap 
              properties={heatmapData.features}
              onPropertySelect={onPropertySelect}
              filters={filters}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}