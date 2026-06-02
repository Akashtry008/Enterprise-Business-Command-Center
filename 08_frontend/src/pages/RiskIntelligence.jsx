import { MOCK, fmt } from '../mockData'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function RiskIntelligence() {
  const summary = { high: 3, medium: 4, low: MOCK.riskScores.length - 7 }
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Risk Intelligence</h2>
        <p className="section-sub">Enterprise risk scoring · Financial · Supply Chain · Customer · HR risk</p>
      </div>
      <div className="kpi-grid">
        {[
          { label:'High Risk Regions',   value: summary.high,   color:'#EF4444' },
          { label:'Medium Risk Regions', value: summary.medium, color:'#F59E0B' },
          { label:'Low Risk Regions',    value: summary.low,    color:'#10D9A0' },
          { label:'Regions Monitored',   value: MOCK.riskScores.length, color:'#00D4FF' },
        ].map(k=>(
          <div key={k.label} className="kpi-card" style={{'--kpi-color':k.color}}>
            <div className="kpi-label">{k.label}</div>
            <div className="kpi-value">{k.value}</div>
          </div>
        ))}
      </div>
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">🛡️ Enterprise Risk Score by Region</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={MOCK.riskScores} layout="vertical" margin={{left:110}}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)"/>
                <XAxis type="number" domain={[0,0.6]} tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>v.toFixed(2)}/>
                <YAxis dataKey="Region_Name" type="category" tick={{fill:'#8B9DBF',fontSize:11}}/>
                <Tooltip formatter={v=>v.toFixed(4)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}}/>
                <Bar dataKey="Enterprise_Risk_Score" radius={[0,4,4,0]}
                  fill="#EF4444"
                  label={{position:'right', fill:'#8B9DBF', fontSize:10, formatter:v=>v.toFixed(2)}}/>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card">
          <div className="card-header"><span className="card-title">🤖 Risk Classification Models</span></div>
          <div className="card-body">
            <table className="model-table">
              <thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>F1</th></tr></thead>
              <tbody>
                {MOCK.mlModels.risk_classification.models.map((m,i)=>(
                  <tr key={i} className={m.model===MOCK.mlModels.risk_classification.best_model?'best-row':''}>
                    <td style={{fontSize:12}}>{m.model}</td>
                    <td>{fmt.pct(m.Accuracy*100)}</td>
                    <td>{fmt.pct(m.Precision*100)}</td>
                    <td>{m.model===MOCK.mlModels.risk_classification.best_model
                      ? <span className="badge badge-low">🏆 {m.F1.toFixed(4)}</span>
                      : m.F1.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div style={{marginTop:20}}>
              <div style={{fontSize:12,color:'var(--text-muted)',marginBottom:10}}>Risk Category Legend</div>
              {[['#EF4444','High Risk','Enterprise risk score > 0.35'],
                ['#F59E0B','Medium Risk','Score between 0.20 – 0.35'],
                ['#10D9A0','Low Risk','Score below 0.20']].map(([c,l,d])=>(
                <div key={l} style={{display:'flex',alignItems:'center',gap:10,marginBottom:8}}>
                  <div style={{width:10,height:10,borderRadius:'50%',background:c,flexShrink:0}}/>
                  <div><span style={{fontSize:12,fontWeight:600,color:'var(--text-primary)'}}>{l}</span>
                    <span style={{fontSize:11,color:'var(--text-muted)',marginLeft:6}}>{d}</span></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <div className="card">
        <div className="card-header"><span className="card-title">🌍 Regional Risk Scorecard</span></div>
        <div className="card-body" style={{overflowX:'auto'}}>
          <table className="data-table">
            <thead><tr><th>Region</th><th>Enterprise Risk</th><th>Score</th><th>Financial Risk</th><th>SC Risk</th></tr></thead>
            <tbody>
              {MOCK.riskScores.map(r=>(
                <tr key={r.Region_Name}>
                  <td style={{fontWeight:600,color:'var(--text-primary)'}}>{r.Region_Name}</td>
                  <td><span className={`badge badge-${r.Enterprise_Risk_Label.toLowerCase()}`}>{r.Enterprise_Risk_Label}</span></td>
                  <td style={{fontFamily:'monospace'}}>{r.Enterprise_Risk_Score.toFixed(4)}</td>
                  <td><span className={`badge badge-${r.Financial_Risk.toLowerCase()}`}>{r.Financial_Risk}</span></td>
                  <td><span className={`badge badge-${r.SC_Risk.toLowerCase()}`}>{r.SC_Risk}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
