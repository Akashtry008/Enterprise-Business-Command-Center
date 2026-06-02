import { MOCK, fmt } from '../mockData'

export default function PredictiveCenter() {
  const models = MOCK.mlModels
  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Predictive Analytics Center</h2>
        <p className="section-sub">Machine learning models · Performance evaluation · Forecast comparisons</p>
      </div>

      <div className="charts-grid-3">
        {/* Regression Models */}
        {['revenue_forecasting', 'demand_forecasting', 'profit_prediction'].map(key => {
          const m = models[key]
          return (
            <div key={key} className="card">
              <div className="card-header"><span className="card-title">📈 {m.task}</span></div>
              <div className="card-body" style={{padding:0}}>
                <table className="model-table" style={{fontSize:11}}>
                  <thead><tr><th>Model</th><th>RMSE</th><th>R²</th></tr></thead>
                  <tbody>
                    {m.models.map((mod, i) => (
                      <tr key={i} className={mod.model===m.best_model?'best-row':''}>
                        <td>{mod.model.replace('Regressor','Reg')}</td>
                        <td>{fmt.num(mod.RMSE)}</td>
                        <td>{mod.R2.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )
        })}

        {/* Classification Models */}
        {['attrition_prediction', 'risk_classification'].map(key => {
          const m = models[key]
          return (
            <div key={key} className="card">
              <div className="card-header"><span className="card-title">🎯 {m.task}</span></div>
              <div className="card-body" style={{padding:0}}>
                <table className="model-table" style={{fontSize:11}}>
                  <thead><tr><th>Model</th><th>Precision</th><th>F1</th></tr></thead>
                  <tbody>
                    {m.models.map((mod, i) => (
                      <tr key={i} className={mod.model===m.best_model?'best-row':''}>
                        <td>{mod.model.replace('Classifier','Clf')}</td>
                        <td>{fmt.pct(mod.Precision*100)}</td>
                        <td>{mod.F1.toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )
        })}

        {/* Clustering */}
        <div className="card">
          <div className="card-header"><span className="card-title">🧩 Customer Segmentation</span></div>
          <div className="card-body" style={{padding:0}}>
             <table className="model-table" style={{fontSize:11}}>
              <thead><tr><th>Metric</th><th>Value</th></tr></thead>
              <tbody>
                <tr><td>Algorithm</td><td style={{fontWeight:600,color:'var(--accent-blue)'}}>K-Means</td></tr>
                <tr><td>Optimal Clusters (k)</td><td style={{fontWeight:600,color:'var(--accent-blue)'}}>4</td></tr>
                <tr><td>Inertia Score</td><td style={{fontWeight:600,color:'var(--accent-blue)'}}>{fmt.num(models.customer_segmentation.inertia_k4)}</td></tr>
                <tr><td>Status</td><td><span className="badge badge-low">Active</span></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
