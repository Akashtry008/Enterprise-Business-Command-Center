import { MOCK, fmt } from '../mockData'
import { AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const COLORS = ['#00D4FF','#7C3AED','#10D9A0','#F59E0B','#EF4444','#EC4899','#6366F1','#14B8A6']

function KPICard({ label, value, sub, badge, color='#00D4FF', icon }) {
  return (
    <div className="kpi-card fade-in" style={{'--kpi-color': color}}>
      {icon && <span className="kpi-icon">{icon}</span>}
      <div className="kpi-label">{label}</div>
      <div className="kpi-value">{value}</div>
      {sub && <div className="kpi-sub">{sub}</div>}
      {badge && <span className={`kpi-badge badge-${badge.dir}`}>{badge.dir==='up'?'▲':'▼'} {badge.text}</span>}
    </div>
  )
}

export default function ExecutiveDashboard() {
  const d = MOCK.executive
  const years = MOCK.revenueByYear

  return (
    <div className="fade-in">
      <div className="section-header">
        <h2 className="section-title">Executive Command Center</h2>
        <p className="section-sub">Global enterprise performance overview — FY 2024 · All Regions · All Segments</p>
      </div>

      {/* KPI Row 1 */}
      <div className="kpi-grid">
        <KPICard label="Total Revenue"    value={fmt.currency(d.total_revenue)} sub="FY 2024 Consolidated" badge={{dir:'up',text:'12.4% YoY'}} color="#00D4FF" icon="💰" />
        <KPICard label="Gross Profit"     value={fmt.currency(d.gross_profit)}  sub="After COGS" badge={{dir:'up',text:'7.6% YoY'}} color="#10D9A0" icon="📈" />
        <KPICard label="Profit Margin"    value={fmt.pct(d.profit_margin_pct)}  sub="Gross Margin %" badge={{dir:'up',text:'+1.8pp'}} color="#7C3AED" icon="🎯" />
        <KPICard label="Total Customers"  value={fmt.num(d.unique_customers)}   sub="Active accounts" badge={{dir:'up',text:'9.2% growth'}} color="#F59E0B" icon="👥" />
        <KPICard label="Avg Order Value"  value={fmt.currency(d.avg_order_value)} sub="Per transaction" color="#EC4899" icon="🛒" />
        <KPICard label="Transactions"     value={fmt.num(d.total_transactions)}  sub="Completed orders" color="#6366F1" icon="📋" />
        <KPICard label="Attrition Rate"   value={fmt.pct(d.attrition_rate_pct)} sub="Enterprise avg" badge={{dir:'down',text:'Monitor'}} color="#EF4444" icon="🧑‍💼" />
        <KPICard label="Avg Performance"  value={`${d.avg_performance_score}/5.0`} sub="Employee score" color="#14B8A6" icon="⭐" />
      </div>

      {/* Revenue Trend */}
      <div className="charts-grid">
        <div className="card">
          <div className="card-header">
            <span className="card-title">📊 Revenue & Profit Trend (2020–2024)</span>
          </div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={260}>
              <AreaChart data={years} margin={{top:5,right:20,left:0,bottom:5}}>
                <defs>
                  <linearGradient id="gRev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%"  stopColor="#00D4FF" stopOpacity={0.25}/>
                    <stop offset="95%" stopColor="#00D4FF" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="gPft" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%"  stopColor="#10D9A0" stopOpacity={0.25}/>
                    <stop offset="95%" stopColor="#10D9A0" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="Year" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:12}} />
                <YAxis stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`$${(v/1e6).toFixed(0)}M`} />
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}} labelStyle={{color:'#F0F6FF'}} itemStyle={{color:'#8B9DBF'}} />
                <Legend />
                <Area type="monotone" dataKey="Revenue" stroke="#00D4FF" fill="url(#gRev)" strokeWidth={2} />
                <Area type="monotone" dataKey="Profit"  stroke="#10D9A0" fill="url(#gPft)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Channel Split */}
        <div className="card">
          <div className="card-header"><span className="card-title">🛒 Revenue by Sales Channel</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={MOCK.channelPerf} dataKey="Revenue" nameKey="Sales_Channel" cx="50%" cy="50%" outerRadius={95} label={({name,percent})=>`${name} ${(percent*100).toFixed(0)}%`} labelLine={false}>
                  {MOCK.channelPerf.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]} />)}
                </Pie>
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Regional & Inventory Summary */}
      <div className="charts-grid">
        <div className="card">
          <div className="card-header"><span className="card-title">🌍 Regional Performance</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={MOCK.regionalPerf.slice(0,6)} layout="vertical" margin={{left:90,right:20}}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis type="number" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} tickFormatter={v=>`$${(v/1e6).toFixed(0)}M`} />
                <YAxis dataKey="Region_Name" type="category" stroke="#4A5568" tick={{fill:'#8B9DBF',fontSize:11}} />
                <Tooltip formatter={v=>fmt.currency(v)} contentStyle={{background:'#0B1120',border:'1px solid rgba(255,255,255,0.1)',borderRadius:8}} />
                <Bar dataKey="Revenue" fill="#7C3AED" radius={[0,4,4,0]} />
                <Bar dataKey="Profit"  fill="#10D9A0" radius={[0,4,4,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header"><span className="card-title">📦 Inventory Health Status</span></div>
          <div className="card-body">
            {MOCK.inventoryStatus.map((s,i) => (
              <div key={s.Status} style={{marginBottom:14}}>
                <div style={{display:'flex',justifyContent:'space-between',marginBottom:5}}>
                  <span style={{fontSize:12,color:'var(--text-secondary)'}}>{s.Status}</span>
                  <span style={{fontSize:12,fontWeight:700,color:'var(--text-primary)'}}>{s.Count.toLocaleString()} <span style={{color:'var(--text-muted)'}}>({s.Pct}%)</span></span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{width:`${s.Pct*4}%`, background:COLORS[i]}} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
