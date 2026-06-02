import { MOCK, fmt } from '../mockData'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
const COLORS = ['#00D4FF','#7C3AED','#10D9A0','#F59E0B','#EF4444']

export default function CustomerAnalytics() {
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Customer Analytics</h2>
        <p className="section-sub">RFM segmentation · CLV · Retention · Growth · K-Means clustering</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'Total Customers',  value: fmt.num(MOCK.executive.unique_customers), color:'#00D4FF' },
          { label:'VIP Customers',    value: fmt.num(MOCK.customerSegments[0].Count),  color:'#7C3AED' },
          { label:'At Risk Customers',value: fmt.num(MOCK.customerSegments[4].Count),  color:'#EF4444' },
          { label:'Avg CLV (VIP)',    value: fmt.currency(MOCK.customerSegments[0].Avg_CLV), color:'#10D9A0' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">👥 Customer Segment Distribution</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={MOCK.customerSegments} dataKey="Count" nameKey="Segment" cx="50%" cy="50%" outerRadius={100} label={({name,percent})=>`${name} ${(percent*100).toFixed(0)}%`} labelLine={false}>
                  {MOCK.customerSegments.map((_,i)=><Cell key={i} fill={COLORS[i]}/>)}
                </Pie>
                <Tooltip contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card">
          <div className="card-header"><span className="card-title">💎 Average CLV by Segment</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={MOCK.customerSegments}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)"/>
                <XAxis dataKey="Segment" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}}/>
                <YAxis stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>fmt.currency(v)}/>
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
                <Bar dataKey="Avg_CLV" fill="#7C3AED" radius={[4,4,0,0]}/>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
      <div className="card" style={{marginBottom:20}}>
        <div className="card-header"><span className="card-title">🤖 K-Means Segmentation Results (k=4)</span></div>
        <div className="card-body">
          <table className="data-table">
            <thead><tr><th>Segment</th><th>Customers</th><th>Avg Revenue</th><th>Avg Orders</th><th>Share</th></tr></thead>
            <tbody>
              {MOCK.mlModels.customer_segmentation.segment_summary.map(r=>(
                <tr key={r.Segment_Label}>
                  <td><span className={`badge badge-${r.Segment_Label==='VIP'?'vip':r.Segment_Label==='At Risk'?'high':'medium'}`}>{r.Segment_Label}</span></td>
                  <td>{fmt.num(r.Count)}</td>
                  <td>{fmt.currency(r.Avg_Revenue)}</td>
                  <td>{r.Avg_Orders.toFixed(1)}</td>
                  <td>
                    <div style={{display:'flex',alignItems:'center',gap:8}}>
                      <div className="progress-bar" style={{width:80}}>
                        <div className="progress-fill" style={{width:`${r.Count/50}%`,background:'#00D4FF'}}/>
                      </div>
                      {fmt.pct(r.Count/49.71)}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
