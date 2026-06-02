# EBCC - Executive Presentation Outline

## Slide 1: Title Slide
- **Title**: Enterprise Business Command Center (EBCC)
- **Subtitle**: Transforming Data into Decision Intelligence
- **Presenter**: Enterprise Data Architecture Team

## Slide 2: The Business Challenge
- Fragmented data across 6 global regions
- Latency in reporting (weeks to generate executive KPIs)
- Reactive decision-making leading to stockouts, high attrition, and missed revenue
- **Goal**: Build a unified, AI-driven command center.

## Slide 3: EBCC Architecture
- **Data Layer**: Centralized MySQL Star Schema (4 Fact, 8 Dim tables)
- **Engineering Layer**: Automated Python ETL pipeline (Clean > Transform > Validate > Load)
- **Intelligence Layer**: Scikit-Learn & XGBoost ML models
- **Visualization Layer**: React + FastAPI dynamic dashboard

## Slide 4: Global Performance (FY 2024)
- **Total Revenue**: $284.75M (+12.4% YoY)
- **Gross Profit**: $97.29M (Margin: 34.2%)
- **Active Customers**: 4,971
- **Highlight**: Sustained year-over-year growth, driven by Electronics & Software categories.

## Slide 5: Predictive Analytics: Revenue & Demand
- **Revenue Forecast**: XGBoost model achieving 0.94 R² score.
- **Demand Prediction**: Automated reorder intelligence identified $8.2M in overstock capital and prevented 42 critical stockouts.
- **Impact**: Shift from historical reporting to predictive alignment.

## Slide 6: Risk Intelligence & Supply Chain
- **Enterprise Risk Score**: Real-time monitoring of Financial, Supply Chain, Customer, and HR risk.
- **Supply Chain Alert**: OTD rate dropped to 74.6% in Africa region due to single-supplier dependency.
- **Action Taken**: Diversified supplier base; activated secondary logistics partners.

## Slide 7: HR & Workforce Intelligence
- **Finding**: High attrition rate (22.4%) identified in the Sales department.
- **Prediction Model**: XGBoost Classifier deployed to predict individual attrition risk (F1=0.78).
- **Action**: HR deployed targeted retention packages to high-risk top performers.

## Slide 8: AI Insights Engine
- **Capability**: Automated, rule-based, and ML-driven recommendation feed.
- **Benefit**: Executives receive prioritized, actionable alerts (Critical, Warning, Notice) rather than just raw data.
- **Example**: "Customer Segment 'At Risk' grew to 18.9%. Recommend launching targeted re-engagement campaign."

## Slide 9: Conclusion & Next Steps
- EBCC is fully operational across 10 modules.
- **Next Steps**:
  1. Integrate live streaming data (Kafka/Spark) for real-time telemetry.
  2. Expand K-Means clustering to product recommendations.
  3. Deploy Power BI and Tableau mobile dashboards for field executives.
