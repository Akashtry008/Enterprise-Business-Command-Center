import { MOCK, fmt } from '../mockData'
import { AreaChart, Area, BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function SalesAnalytics() {
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Sales Analytics</h2>
        <p className="section-sub">Revenue performance · Product analytics · Regional breakdown · Forecasting</p>
      </div>

      <div className="kpi-grid">
        {[
          { label:'Total Revenue',    value:fmt.currency(MOCK.executive.total_revenue), color:'#00D4FF' },
          { label:'YoY Growth',       value:fmt.pct(MOCK.executive.revenue_yoy_growth_pct), color:'#10D9A0' },
          { label:'Avg Order Value',  value:fmt.currency(MOCK.executive.avg_order_value), color:'#7C3AED' },
          { label:'Total Orders',     value:fmt.num(MOCK.executive.total_transactions), color:'#F59E0B' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>

      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">📈 Monthly Revenue Trend</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={MOCK.revenueByMonth}>
                <defs>
                  <linearGradient id="gM" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00D4FF" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#00D4FF" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="Month_Name" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} />
                <YAxis stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`$${(v/1e6).toFixed(0)}M`} />
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}} />
                <Area type="monotone" dataKey="Revenue" stroke="#00D4FF" fill="url(#gM)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header"><span className="card-title">🏷️ Revenue by Category</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={MOCK.categoryPerf} layout="vertical" margin={{left:110}}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis type="number" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:10}} tickFormatter={v=>`$${(v/1e6).toFixed(0)}M`} />
                <YAxis dataKey="Category" type="category" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} />
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}} />
                <Bar dataKey="Revenue" fill="#7C3AED" radius={[0,4,4,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* ML Forecast */}
      <div className="card" style={{marginBottom:20}}>
        <div className="card-header"><span className="card-title">🔮 Revenue Forecasting Model Results</span></div>
        <div className="card-body">
          <table className="model-table">
            <thead><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>R² Score</th><th>Status</th></tr></thead>
            <tbody>
              {MOCK.mlModels.revenue_forecasting.models.map((m,i)=>(
                <tr key={i} className={m.model===MOCK.mlModels.revenue_forecasting.best_model?'best-row':''}>
                  <td>{m.model}</td>
                  <td>{fmt.currency(m.MAE)}</td>
                  <td>{fmt.currency(m.RMSE)}</td>
                  <td>{m.R2.toFixed(4)}</td>
                  <td>{m.model===MOCK.mlModels.revenue_forecasting.best_model ? <span className="badge badge-low">🏆 Best</span> : <span className="badge badge-medium">Runner-up</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Category Table */}
      <div className="card">
        <div className="card-header"><span className="card-title">📊 Category Performance Detail</span></div>
        <div className="card-body" style={{overflowX:'auto'}}>
          <table className="data-table">
            <thead><tr><th>Category</th><th>Revenue</th><th>Profit</th><th>Margin %</th><th>Revenue Share</th></tr></thead>
            <tbody>
              {MOCK.categoryPerf.map(r=>(
                <tr key={r.Category}>
                  <td style={{fontWeight:600,color:'var(--text-primary)'}}>{r.Category}</td>
                  <td>{fmt.currency(r.Revenue)}</td>
                  <td>{fmt.currency(r.Profit)}</td>
                  <td><span className={`badge badge-${r.Margin_Pct>40?'low':r.Margin_Pct>25?'medium':'high'}`}>{fmt.pct(r.Margin_Pct)}</span></td>
                  <td>
                    <div style={{display:'flex',alignItems:'center',gap:8}}>
                      <div className="progress-bar" style={{width:80}}>
                        <div className="progress-fill" style={{width:`${r.Revenue_Share_Pct*3}%`,background:'#00D4FF'}}/>
                      </div>
                      {fmt.pct(r.Revenue_Share_Pct)}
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
