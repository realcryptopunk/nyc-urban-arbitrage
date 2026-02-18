'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Activity, Clock, CheckCircle, AlertTriangle, XCircle } from 'lucide-react';
import { AgentActivity } from '@/lib/types';
import { useActivityFeedPolling } from '@/hooks/use-polling';
import { formatDistanceToNow } from 'date-fns';

interface ActivityFeedProps {
  activities?: AgentActivity[];
}

export function ActivityFeed({ activities: initialActivities }: ActivityFeedProps) {
  const { data: polledActivities } = useActivityFeedPolling();
  const activities = polledActivities || initialActivities || [];

  const getAgentIcon = (agentType: AgentActivity['agentType']) => {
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

  const getResultIcon = (result: AgentActivity['result']) => {
    switch (result) {
      case 'Success':
        return <CheckCircle className="h-4 w-4 text-emerald-400" />;
      case 'Warning':
        return <AlertTriangle className="h-4 w-4 text-yellow-400" />;
      case 'Error':
        return <XCircle className="h-4 w-4 text-red-400" />;
      default:
        return <Clock className="h-4 w-4 text-blue-400" />;
    }
  };

  const getResultColor = (result: AgentActivity['result']) => {
    switch (result) {
      case 'Success':
        return 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
      case 'Warning':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
      case 'Error':
        return 'bg-red-500/20 text-red-400 border-red-500/30';
      default:
        return 'bg-blue-500/20 text-blue-400 border-blue-500/30';
    }
  };

  return (
    <Card className="bg-zinc-900/50 border-zinc-800">
      <CardHeader>
        <CardTitle className="text-lg font-semibold text-white flex items-center gap-2">
          <Activity className="h-5 w-5" />
          Recent Activity
        </CardTitle>
      </CardHeader>

      <CardContent className="p-0">
        <ScrollArea className="h-96">
          <div className="space-y-4 p-6 pt-0">
            {activities.length === 0 ? (
              <div className="text-center py-8">
                <Activity className="h-12 w-12 text-zinc-600 mx-auto mb-2" />
                <p className="text-zinc-500">No recent activity</p>
              </div>
            ) : (
              activities.map((activity, index) => (
                <div key={activity.id} className="flex items-start space-x-3 pb-4">
                  {/* Agent Icon */}
                  <div className="flex-shrink-0">
                    <div className="flex h-8 w-8 items-center justify-center rounded-full bg-zinc-800">
                      <span className="text-sm">
                        {getAgentIcon(activity.agentType)}
                      </span>
                    </div>
                  </div>

                  {/* Activity Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <span className="text-sm font-medium text-white">
                          {activity.agentName}
                        </span>
                        <Badge variant="outline" className="text-xs">
                          {activity.action}
                        </Badge>
                        {activity.result && (
                          <Badge 
                            variant="outline" 
                            className={`text-xs border ${getResultColor(activity.result)}`}
                          >
                            <div className="flex items-center gap-1">
                              {getResultIcon(activity.result)}
                              {activity.result}
                            </div>
                          </Badge>
                        )}
                      </div>
                      <span className="text-xs text-zinc-500">
                        {formatDistanceToNow(new Date(activity.timestamp), { addSuffix: true })}
                      </span>
                    </div>

                    <p className="mt-1 text-sm text-zinc-300">
                      {activity.description}
                    </p>

                    {/* Property Link */}
                    {activity.propertyAddress && (
                      <div className="mt-2">
                        <Button
                          variant="link"
                          size="sm"
                          className="p-0 h-auto text-blue-400 hover:text-blue-300"
                        >
                          📍 {activity.propertyAddress}
                        </Button>
                      </div>
                    )}

                    {/* Metadata */}
                    {activity.metadata && (
                      <div className="mt-2 flex items-center space-x-4 text-xs text-zinc-500">
                        {activity.metadata.duration && (
                          <span>
                            Duration: {Math.floor(activity.metadata.duration / 60)}m {activity.metadata.duration % 60}s
                          </span>
                        )}
                        {activity.metadata.itemsProcessed && (
                          <span>
                            Processed: {activity.metadata.itemsProcessed} items
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}