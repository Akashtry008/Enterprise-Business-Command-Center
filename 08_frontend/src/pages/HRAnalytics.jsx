import { MOCK, fmt } from '../mockData'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function HRAnalytics() {
  const kpis = MOCK.executive
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">HR Analytics</h2>
        <p className="section-sub">Attrition · Performance · Compensation · Predictive workforce intelligence</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'Total Employees',    value:'3,000',                            color:'#00D4FF' },
          { label:'Attrition Rate',     value:fmt.pct(kpis.attrition_rate_pct),  color:'#EF4444' },
          { label:'Avg Performance',    value:`${kpis.avg_performance_score}/5.0`, color:'#10D9A0' },
          { label:'Avg Base Salary',    value:fmt.currency(84200),               color:'#7C3AED' },
          { label:'Avg Satisfaction',   value:'3.8 / 5.0',                       color:'#F59E0B' },
          { label:'Avg Training Hours', value:'42 hrs/yr',                        color:'#6366F1' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">📉 Attrition by Department</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={MOCK.attritionByDept} layout="vertical" margin={{left:110}}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)"/>
                <XAxis type="number" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`${v}%`}/>
                <YAxis dataKey="Department_Name" type="category" tick={{fill:'#8B9DBF',fontSize:11}}/>
                <Tooltip formatter={v=>`${v}%`} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
                <Bar dataKey="Attrition_Rate_Pct" fill="#EF4444" radius={[0,4,4,0]}/>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card">
          <div className="card-header"><span className="card-title">🤖 Attrition Prediction Models</span></div>
          <div className="card-body">
            <table className="model-table">
              <thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead>
              <tbody>
                {MOCK.mlModels.attrition_prediction.models.map((m,i)=>(
                  <tr key={i} className={m.model===MOCK.mlModels.attrition_prediction.best_model?'best-row':''}>
                    <td style={{fontSize:12}}>{m.model}</td>
                    <td>{fmt.pct(m.Accuracy*100)}</td>
                    <td>{fmt.pct(m.Precision*100)}</td>
                    <td>{fmt.pct(m.Recall*100)}</td>
                    <td>{m.model===MOCK.mlModels.attrition_prediction.best_model
                      ? <span className="badge badge-low">🏆 {m.F1.toFixed(4)}</span>
                      : m.F1.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
      <div className="card">
        <div className="card-header"><span className="card-title">📊 Department Detail</span></div>
        <div className="card-body" style={{overflowX:'auto'}}>
          <table className="data-table">
            <thead><tr><th>Department</th><th>Attrition Rate</th><th>Avg Performance</th><th>Avg Salary</th><th>Risk</th></tr></thead>
            <tbody>
              {MOCK.attritionByDept.map(d=>(
                <tr key={d.Department_Name}>
                  <td style={{fontWeight:600,color:'var(--text-primary)'}}>{d.Department_Name}</td>
                  <td><span className={`badge badge-${d.Attrition_Rate_Pct>20?'high':d.Attrition_Rate_Pct>13?'medium':'low'}`}>{fmt.pct(d.Attrition_Rate_Pct)}</span></td>
                  <td>{d.Avg_Perf.toFixed(1)} / 5.0</td>
                  <td>{fmt.currency(d.Avg_Salary)}</td>
                  <td><span className={`badge badge-${d.Attrition_Rate_Pct>20?'high':d.Attrition_Rate_Pct>13?'medium':'low'}`}>{d.Attrition_Rate_Pct>20?'High':d.Attrition_Rate_Pct>13?'Medium':'Low'}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
