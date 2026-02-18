'use client';

import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { StrategyType } from '@/lib/types';

interface StrategyPillProps {
  strategy: StrategyType;
  className?: string;
}

export function StrategyPill({ strategy, className }: StrategyPillProps) {
  const getStrategyColor = (strategy: StrategyType) => {
    switch (strategy) {
      case 'BRRRR':
        return 'bg-emerald-400/20 text-emerald-400 border-emerald-400/30';
      case 'Development':
        return 'bg-blue-400/20 text-blue-400 border-blue-400/30';
      case 'Distressed':
        return 'bg-red-400/20 text-red-400 border-red-400/30';
      case 'Value-Add':
        return 'bg-amber-400/20 text-amber-400 border-amber-400/30';
      case 'Wholesale':
        return 'bg-purple-400/20 text-purple-400 border-purple-400/30';
      default:
        return 'bg-zinc-400/20 text-zinc-400 border-zinc-400/30';
    }
  };

  const getStrategyIcon = (strategy: StrategyType) => {
    switch (strategy) {
      case 'BRRRR':
        return '🟢';
      case 'Development':
        return '🔵';
      case 'Distressed':
        return '🔴';
      case 'Value-Add':
        return '🟡';
      case 'Wholesale':
        return '⚪';
      default:
        return '⚫';
    }
  };

  return (
    <Badge 
      variant="outline"
      className={cn(
        'text-xs font-medium px-3 py-1 border',
        getStrategyColor(strategy),
        className
      )}
    >
      {getStrategyIcon(strategy)} {strategy}
    </Badge>
  );
}