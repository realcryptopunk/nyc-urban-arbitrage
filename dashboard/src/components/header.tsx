'use client';

import { Building2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { useAgentStatusPolling } from '@/hooks/use-polling';
import { AgentStatus } from '@/lib/types';

interface HeaderProps {
  totalProperties: number;
  activeOpportunities: number;
  hotDeals: number;
}

export function Header({ totalProperties, activeOpportunities, hotDeals }: HeaderProps) {
  const { data: agentStatus } = useAgentStatusPolling();

  const getStatusColor = (status: AgentStatus['status']) => {
    switch (status) {
      case 'Running':
        return 'bg-emerald-500';
      case 'Stopped':
        return 'bg-zinc-500';
      case 'Error':
        return 'bg-red-500';
      default:
        return 'bg-zinc-500';
    }
  };

  const getStatusEmoji = (agentType: AgentStatus['type']) => {
    switch (agentType) {
      case 'Beagle':
        return '🐕';
      case 'Underwriter':
        return '📊';
      case 'Specter':
        return '🔍';
      default:
        return '🤖';
    }
  };

  return (
    <header className="sticky top-0 z-50 w-full border-b border-zinc-800 bg-zinc-950/95 backdrop-blur supports-[backdrop-filter]:bg-zinc-950/60">
      <div className="container flex h-16 items-center justify-between px-6">
        {/* Left: Branding */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <Building2 className="h-6 w-6 text-blue-400" />
            <h1 className="text-xl font-bold tracking-tight">
              <span className="text-white">NYC</span>
              <span className="text-blue-400"> Urban Arbitrage</span>
            </h1>
          </div>
        </div>

        {/* Center: Agent Status */}
        <div className="flex items-center space-x-4">
          {agentStatus?.map((agent) => (
            <div key={agent.name} className="flex items-center space-x-2">
              <div className="flex items-center space-x-1">
                <span className="text-sm">{getStatusEmoji(agent.type)}</span>
                <span className="text-sm font-medium text-zinc-300">{agent.name}</span>
                <div className={`h-2 w-2 rounded-full ${getStatusColor(agent.status)}`} />
              </div>
            </div>
          ))}
        </div>

        {/* Right: Key Stats */}
        <div className="flex items-center space-x-6 text-sm">
          <div className="text-zinc-300">
            <span className="font-mono font-bold text-white">{totalProperties.toLocaleString()}</span>
            <span className="ml-1">Properties</span>
          </div>
          <div className="text-zinc-300">
            <span className="font-mono font-bold text-emerald-400">{activeOpportunities}</span>
            <span className="ml-1">Opportunities</span>
          </div>
          <div className="text-zinc-300">
            <span className="font-mono font-bold text-red-400">{hotDeals}</span>
            <span className="ml-1">Hot Deals</span>
          </div>
        </div>
      </div>
    </header>
  );
}