'use client';

import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Building, MapPin, Calendar, Ruler, Home, TrendingUp, FileText } from 'lucide-react';
import { Deal, PropertyFeature } from '@/lib/types';
import { ScoreBadge } from './score-badge';
import { StrategyPill } from './strategy-pill';

interface PropertyDetailProps {
  isOpen: boolean;
  onClose: () => void;
  property: Deal | PropertyFeature['properties'] | null;
}

export function PropertyDetail({ isOpen, onClose, property }: PropertyDetailProps) {
  if (!property) return null;

  // Check if it's a Deal or just property properties
  const isDeal = 'stage' in property;
  const propertyData = property as Deal;

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const formatPercent = (value: number) => {
    return `${(value * 100).toFixed(1)}%`;
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto bg-zinc-900 border-zinc-700">
        <DialogHeader>
          <div className="flex items-center justify-between">
            <div>
              <DialogTitle className="text-xl font-bold text-white flex items-center gap-2">
                <Building className="h-5 w-5" />
                {property.address}
              </DialogTitle>
              <div className="flex items-center gap-2 mt-2">
                <Badge variant="secondary">{property.borough}</Badge>
                <StrategyPill strategy={property.strategy} />
                <ScoreBadge score={property.dealScore} />
                {isDeal && (
                  <Badge className="bg-blue-600 text-blue-100">
                    {propertyData.stage}
                  </Badge>
                )}
              </div>
            </div>
            <div className="text-right">
              <div className="text-2xl font-mono font-bold text-white">
                {formatCurrency(property.estimatedValue)}
              </div>
              <div className="text-sm text-zinc-400">Estimated Value</div>
            </div>
          </div>
        </DialogHeader>

        <Tabs defaultValue="overview" className="w-full">
          <TabsList className="grid w-full grid-cols-4 bg-zinc-800/50">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="proforma">Pro-Forma</TabsTrigger>
            <TabsTrigger value="analysis">Strategy Analysis</TabsTrigger>
            <TabsTrigger value="history">History</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Property Image Placeholder */}
              <Card className="bg-zinc-800/50 border-zinc-700">
                <CardContent className="p-4">
                  <div className="aspect-video bg-zinc-700/50 rounded-lg flex items-center justify-center">
                    <div className="text-center">
                      <Building className="h-12 w-12 text-zinc-500 mx-auto mb-2" />
                      <p className="text-zinc-400 text-sm">Street View Coming Soon</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Key Stats */}
              <div className="space-y-4">
                <Card className="bg-zinc-800/50 border-zinc-700">
                  <CardHeader className="pb-3">
                    <CardTitle className="text-base">Property Details</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-zinc-400">BBL:</span>
                      <span className="font-mono">{property.bbl}</span>
                    </div>
                    {isDeal && (
                      <>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Year Built:</span>
                          <span className="font-mono">{propertyData.yearBuilt}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Total Units:</span>
                          <span className="font-mono">{propertyData.totalUnits}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Floors:</span>
                          <span className="font-mono">{propertyData.floors}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Lot Size:</span>
                          <span className="font-mono">{propertyData.lotSize.toLocaleString()} sq ft</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Building Size:</span>
                          <span className="font-mono">{propertyData.buildingSize.toLocaleString()} sq ft</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">Zoning:</span>
                          <span className="font-mono">{propertyData.zoning}</span>
                        </div>
                      </>
                    )}
                  </CardContent>
                </Card>

                <Card className="bg-zinc-800/50 border-zinc-700">
                  <CardHeader className="pb-3">
                    <CardTitle className="text-base">Financial Metrics</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-zinc-400">Cap Rate:</span>
                      <span className="font-mono text-emerald-400">{formatPercent(property.capRate)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-zinc-400">Estimated Value:</span>
                      <span className="font-mono">{formatCurrency(property.estimatedValue)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-zinc-400">Spread:</span>
                      <span className="font-mono text-emerald-400">+{formatCurrency(property.spread)}</span>
                    </div>
                    {isDeal && (
                      <>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">FAR Used:</span>
                          <span className="font-mono">{propertyData.farUsed.toFixed(1)}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-zinc-400">FAR Max:</span>
                          <span className="font-mono">{propertyData.farMax.toFixed(1)}</span>
                        </div>
                      </>
                    )}
                  </CardContent>
                </Card>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="proforma" className="space-y-4">
            <Card className="bg-zinc-800/50 border-zinc-700">
              <CardHeader>
                <CardTitle>Pro-Forma Analysis</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8">
                  <FileText className="h-12 w-12 text-zinc-600 mx-auto mb-2" />
                  <p className="text-zinc-500">Pro-forma analysis coming soon</p>
                  <p className="text-xs text-zinc-600">Full income/expense breakdown</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="analysis" className="space-y-4">
            <Card className="bg-zinc-800/50 border-zinc-700">
              <CardHeader>
                <CardTitle>Strategy-Specific Analysis</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8">
                  <TrendingUp className="h-12 w-12 text-zinc-600 mx-auto mb-2" />
                  <p className="text-zinc-500">Strategy analysis coming soon</p>
                  <p className="text-xs text-zinc-600">BRRRR, Development, Distressed analysis</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="history" className="space-y-4">
            <Card className="bg-zinc-800/50 border-zinc-700">
              <CardHeader>
                <CardTitle>Transaction History</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8">
                  <Calendar className="h-12 w-12 text-zinc-600 mx-auto mb-2" />
                  <p className="text-zinc-500">Transaction history coming soon</p>
                  <p className="text-xs text-zinc-600">ACRIS sales, mortgages, filings</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        <div className="flex justify-end gap-2 mt-4">
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
          <Button className="bg-blue-600 hover:bg-blue-700">
            Generate LOI
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}