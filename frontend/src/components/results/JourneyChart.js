// The full-mock journey line chart (recharts), moved out of LearningMeters.js unchanged so recharts (~109 KB) loads only when this chart
// is actually drawn, not with every page that imports LearningMeters (the AITS hub for every visitor) (speed plan, 5 Dec).
import React from 'react';
import {ResponsiveContainer,LineChart,Line,XAxis,YAxis,CartesianGrid,Tooltip,Legend} from 'recharts';

export default function JourneyChart({chart}){
 return <ResponsiveContainer width="100%" height={300}><LineChart data={chart} margin={{top:20,right:10,left:0,bottom:8}}><CartesianGrid vertical={false} stroke="var(--line)"/><XAxis dataKey="index" height={42} tick={{fontSize:11}} minTickGap={22} label={{value:'Mock attempt #',position:'insideBottom',offset:0,fontSize:11}}/><YAxis yAxisId="marks" width={54} tick={{fontSize:11}} domain={['auto','auto']} label={{value:'Score (marks)',angle:-90,position:'insideLeft',fontSize:11}}/><YAxis yAxisId="accuracy" orientation="right" width={54} domain={[0,100]} unit="%" tick={{fontSize:11}} label={{value:'Accuracy (%)',angle:90,position:'insideRight',fontSize:11}}/><Tooltip labelFormatter={(_,items)=>items?.[0]?.payload?.title||'Mock attempt'} formatter={(v,name)=>[v,name]}/><Legend wrapperStyle={{paddingTop:14}}/><Line yAxisId="marks" type="linear" dataKey="score" name="Score (marks)" stroke="var(--warning)" strokeWidth={3} dot={{r:4}} activeDot={{r:6}}/><Line yAxisId="accuracy" type="linear" dataKey="accuracy" name="Accuracy (%)" stroke="var(--success)" strokeWidth={2} dot={false} connectNulls={false}/></LineChart></ResponsiveContainer>;
}
