# Trader Behavior Insights – Data Science Assignment

This project analyzes the relationship between Bitcoin market sentiment (Fear & Greed Index) and trader performance on the Hyperliquid platform.

## Project Structure
- `advanced_analysis.py`: Main script for trader segmentation and behavioral pattern discovery.
- `trader_insights.py`: Baseline analysis for PnL and win rates across sentiment categories.
- `Executive_Summary.md`: A high-level summary of key findings and strategy recommendations.
- `requirements.txt`: Python dependencies required to run the analysis.
- `Visuals/`: Directory containing generated PNG charts. (Files are in the root directory for now)

## Key Findings
- **The Contrarian Edge**: Our analysis confirmed that traders following a contrarian approach (buying in extreme fear, selling in extreme greed) have an **88.68% win rate**.
- **Elite Trader Behavior**: Top-performing traders are significantly more active during high-fear periods compared to average traders.

## Visual Insights
| Cumulative PnL vs Sentiment | Trading Activity by Segment |
| :---: | :---: |
| ![PnL](plots/cum_pnl_vs_sentiment.png) | ![Activity](plots/trading_activity_by_segment.png) |

> **Note**: These visualizations highlight the behavioral shift of "Elite" traders during market sentiment extremes.

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the analysis:
   ```bash
   python advanced_analysis.py
   ```

## Contact
Candidate for Junior Data Scientist position.
