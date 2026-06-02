import { MOCK, fmt } from '../mockData'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
const COLORS = ['#10D9A0','#F59E0B','#7C3AED','#EF4444','#6366F1']

export default function Inventory() {
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Inventory Analytics</h2>
        <p className="section-sub">Stock health · Turnover · Demand forecasting · Reorder intelligence</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'Total SKUs Tracked', value:'4,100',    color:'#00D4FF' },
          { label:'In Stock',           value:'2,840',    color:'#10D9A0' },
          { label:'Out of Stock',       value:'180',      color:'#EF4444' },
          { label:'Overstock Items',    value:'340',      color:'#F59E0B' },
          { label:'Dead Stock Items',   value:'120',      color:'#6366F1' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">📦 Inventory Status Breakdown</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={MOCK.inventoryStatus} dataKey="Count" nameKey="Status" cx="50%" cy="50%" outerRadius={95} label={({name,percent})=>`${name} ${(percent*100).toFixed(0)}%`} labelLine={false}>
                  {MOCK.inventoryStatus.map((_,i)=><Cell key={i} fill={COLORS[i]}/>)}
                </Pie>
                <Tooltip contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card">
          <div className="card-header"><span className="card-title">🔮 Demand Forecast Model Results</span></div>
          <div className="card-body">
            <table className="model-table">
              <thead><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>R²</th><th>Status</th></tr></thead>
              <tbody>
                {MOCK.mlModels.demand_forecasting.models.map((m,i)=>(
                  <tr key={i} className={m.model===MOCK.mlModels.demand_forecasting.best_model?'best-row':''}>
                    <td>{m.model}</td><td>{m.MAE.toFixed(2)}</td><td>{m.RMSE.toFixed(2)}</td><td>{m.R2.toFixed(4)}</td>
                    <td>{m.model===MOCK.mlModels.demand_forecasting.best_model?<span className="badge badge-low">🏆 Best</span>:<span className="badge badge-medium">Runner-up</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div style={{marginTop:20}}>
              <div style={{fontSize:13,color:'var(--text-secondary)',marginBottom:10}}>Reorder Intelligence</div>
              {[{cat:'Electronics',count:42,urgency:'Critical'},{cat:'Healthcare',count:28,urgency:'High'},{cat:'Industrial',count:35,urgency:'Medium'}].map(r=>(
                <div key={r.cat} className="stat-row">
                  <span className="stat-label">{r.cat}</span>
                  <div style={{display:'flex',gap:8,alignItems:'center'}}>
                    <span className="stat-value">{r.count} SKUs</span>
                    <span className={`badge badge-${r.urgency==='Critical'?'high':r.urgency==='High'?'high':'medium'}`}>{r.urgency}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
