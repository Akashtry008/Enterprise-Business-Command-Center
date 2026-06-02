import { MOCK, fmt } from '../mockData'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function SupplyChain() {
  const overall = { total_shipments:15000, otd_rate_pct:88.4, avg_delay_days:1.8, total_spend:136800000, avg_defect_rate:0.9 }
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Supply Chain Analytics</h2>
        <p className="section-sub">Supplier performance · Shipment analysis · Delay intelligence · OTD tracking</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'Total Shipments',   value: fmt.num(overall.total_shipments),   color:'#00D4FF' },
          { label:'OTD Rate',          value: fmt.pct(overall.otd_rate_pct),      color:'#10D9A0' },
          { label:'Avg Delay (Days)',   value: overall.avg_delay_days.toFixed(1),  color:'#F59E0B' },
          { label:'Total Spend',       value: fmt.currency(overall.total_spend),  color:'#7C3AED' },
          { label:'Avg Defect Rate',   value: fmt.pct(overall.avg_defect_rate),   color:'#EF4444' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="card" style={{marginBottom:20}}>
        <div className="card-header"><span className="card-title">📊 OTD Rate by Supplier</span></div>
        <div className="card-body">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={MOCK.supplierPerf} layout="vertical" margin={{left:160}}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)"/>
              <XAxis type="number" domain={[0,100]} tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`${v}%`}/>
              <YAxis dataKey="Supplier_Name" type="category" tick={{fill:'#8B9DBF',fontSize:11}}/>
              <Tooltip formatter={v=>`${v}%`} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
              <Bar dataKey="OTD_Rate_Pct" fill="#00D4FF" radius={[0,4,4,0]}/>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="card">
        <div className="card-header"><span className="card-title">🏭 Supplier Scorecard</span></div>
        <div className="card-body" style={{overflowX:'auto'}}>
          <table className="data-table">
            <thead><tr><th>Supplier</th><th>OTD Rate</th><th>Avg Delay</th><th>Defect Rate</th><th>Total Spend</th><th>Risk</th></tr></thead>
            <tbody>
              {MOCK.supplierPerf.map(s=>(
                <tr key={s.Supplier_Name}>
                  <td style={{fontWeight:600,color:'var(--text-primary)'}}>{s.Supplier_Name}</td>
                  <td><span className={`badge badge-${s.OTD_Rate_Pct>=90?'low':s.OTD_Rate_Pct>=80?'medium':'high'}`}>{fmt.pct(s.OTD_Rate_Pct)}</span></td>
                  <td>{s.Avg_Delay.toFixed(1)} days</td>
                  <td>{fmt.pct(s.Avg_Defect_Rate)}</td>
                  <td>{fmt.currency(s.Total_Spend)}</td>
                  <td><span className={`badge badge-${s.OTD_Rate_Pct>=90?'low':s.OTD_Rate_Pct>=80?'medium':'high'}`}>{s.OTD_Rate_Pct>=90?'Low':s.OTD_Rate_Pct>=80?'Medium':'High'}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
