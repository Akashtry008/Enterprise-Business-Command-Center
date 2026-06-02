import { MOCK } from '../mockData'

export default function AIInsights() {
  const insights = MOCK.aiInsights
  const count = { High: 0, Medium: 0, Low: 0, Positive: 0 }
  insights.forEach(i => count[i.severity]++)

  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">AI Business Insights</h2>
        <p className="section-sub">Automated recommendations · Anomaly detection · Strategic alerts</p>
      </div>

      <div className="kpi-grid">
        <div className="kpi-card" style={{'--kpi-color':'#EF4444'}}>
          <div className="kpi-label">Critical Alerts</div>
          <div className="kpi-value">{count.High}</div>
          <div className="kpi-sub">Require immediate action</div>
        </div>
        <div className="kpi-card" style={{'--kpi-color':'#F59E0B'}}>
          <div className="kpi-label">Warnings</div>
          <div className="kpi-value">{count.Medium}</div>
          <div className="kpi-sub">Monitor closely</div>
        </div>
        <div className="kpi-card" style={{'--kpi-color':'#00D4FF'}}>
          <div className="kpi-label">Notices</div>
          <div className="kpi-value">{count.Low}</div>
          <div className="kpi-sub">Informational</div>
        </div>
        <div className="kpi-card" style={{'--kpi-color':'#10D9A0'}}>
          <div className="kpi-label">Positive Outcomes</div>
          <div className="kpi-value">{count.Positive}</div>
          <div className="kpi-sub">Wins & Successes</div>
        </div>
      </div>

      <div className="card">
        <div className="card-header"><span className="card-title">🧠 Generated Recommendations Engine</span></div>
        <div className="card-body">
          {insights.map((ins, i) => {
            const colors = {
              High: '#EF4444', Medium: '#F59E0B', Low: '#00D4FF', Positive: '#10D9A0'
            }
            const color = colors[ins.severity]
            return (
              <div key={i} className="insight-item">
                <div className="insight-dot" style={{background: color, boxShadow: `0 0 10px ${color}`}} />
                <div className="insight-content">
                  <div className="insight-cat" style={{color}}>{ins.category} · {ins.severity} Priority</div>
                  <div className="insight-msg">{ins.message}</div>
                  <div className="insight-action"><strong>Recommended Action:</strong> {ins.action}</div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
