'use client';

import { ResponsiveContainer, LineChart, Line } from 'recharts';
import type { TrendPoint } from '@/lib/types';

interface SparklineChartProps {
  data: TrendPoint[];
  color?: string;
}

export function SparklineChart({ data, color = '#3b82f6' }: SparklineChartProps) {
  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={data}>
        <Line type="monotone" dataKey="value" stroke={color} strokeWidth={1.5} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
