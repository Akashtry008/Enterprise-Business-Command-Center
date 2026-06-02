import { MOCK, fmt } from '../mockData'
import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function Financial() {
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Financial Analytics</h2>
        <p className="section-sub">P&L · EBITDA · Budget vs Actual · Profit prediction · Margin analysis</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'Total Revenue FY24',  value: fmt.currency(284750000),  color:'#00D4FF' },
          { label:'Gross Profit FY24',   value: fmt.currency(97290000),   color:'#10D9A0' },
          { label:'Est. EBITDA FY24',    value: fmt.currency(77832000),   color:'#7C3AED' },
          { label:'Gross Margin',        value: fmt.pct(34.2),            color:'#F59E0B' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="card" style={{marginBottom:20}}>
        <div className="card-header"><span className="card-title">💰 P&L Overview (2020–2024)</span></div>
        <div className="card-body">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={MOCK.pnl}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)"/>
              <XAxis dataKey="Year" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:12}}/>
              <YAxis stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`$${(v/1e6).toFixed(0)}M`}/>
              <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
              <Legend/>
              <Bar dataKey="Revenue"      fill="#00D4FF" radius={[4,4,0,0]}/>
              <Bar dataKey="Gross_Profit" fill="#10D9A0" radius={[4,4,0,0]}/>
              <Bar dataKey="Est_EBITDA"   fill="#7C3AED" radius={[4,4,0,0]}/>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">📊 P&L Detail Table</span></div>
          <div className="card-body" style={{overflowX:'auto'}}>
            <table className="data-table">
              <thead><tr><th>Year</th><th>Revenue</th><th>COGS</th><th>Gross Profit</th><th>Margin %</th><th>Est. EBITDA</th></tr></thead>
              <tbody>
                {MOCK.pnl.map(r=>(
                  <tr key={r.Year}>
                    <td style={{fontWeight:700,color:'var(--text-primary)'}}>{r.Year}</td>
                    <td>{fmt.currency(r.Revenue)}</td>
                    <td>{fmt.currency(r.Cost)}</td>
                    <td>{fmt.currency(r.Gross_Profit)}</td>
                    <td><span className={`badge badge-${r.Gross_Margin_Pct>30?'low':'medium'}`}>{fmt.pct(r.Gross_Margin_Pct)}</span></td>
                    <td>{fmt.currency(r.Est_EBITDA)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="card">
          <div className="card-header"><span className="card-title">🔮 Profit Prediction Model</span></div>
          <div className="card-body">
            <table className="model-table">
              <thead><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>R²</th></tr></thead>
              <tbody>
                {MOCK.mlModels.profit_prediction.models.map((m,i)=>(
                  <tr key={i} className={m.model===MOCK.mlModels.profit_prediction.best_model?'best-row':''}>
                    <td>{m.model}</td><td>{fmt.currency(m.MAE)}</td><td>{fmt.currency(m.RMSE)}</td><td>{m.R2.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div style={{marginTop:20}}>
              <div style={{fontSize:12,color:'var(--text-muted)',marginBottom:8}}>Category Profitability Ranking</div>
              {MOCK.categoryPerf.slice(0,5).map(c=>(
                <div key={c.Category} style={{marginBottom:10}}>
                  <div style={{display:'flex',justifyContent:'space-between',marginBottom:4}}>
                    <span style={{fontSize:12,color:'var(--text-secondary)'}}>{c.Category}</span>
                    <span style={{fontSize:12,fontWeight:700,color:'var(--accent-green)'}}>{fmt.pct(c.Margin_Pct)}</span>
                  </div>
                  <div className="progress-bar"><div className="progress-fill" style={{width:`${c.Margin_Pct*1.5}%`,background:'#10D9A0'}}/></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
