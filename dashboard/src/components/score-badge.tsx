'use client';

import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

interface ScoreBadgeProps {
  score: number;
  className?: string;
}

export function ScoreBadge({ score, className }: ScoreBadgeProps) {
  const getScoreColor = (score: number) => {
    if (score >= 90) return 'bg-red-500 text-white animate-pulse';
    if (score >= 70) return 'bg-emerald-500 text-white';
    if (score >= 50) return 'bg-yellow-500 text-black';
    return 'bg-zinc-600 text-zinc-300';
  };

  const getScoreIcon = (score: number) => {
    if (score >= 90) return '🔥';
    return '';
  };

  return (
    <Badge 
      className={cn(
        'font-mono font-bold text-xs px-2 py-1',
        getScoreColor(score),
        className
      )}
    >
      {getScoreIcon(score)} {score}
    </Badge>
  );
}