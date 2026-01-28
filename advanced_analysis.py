import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set visualization style
plt.style.use('ggplot')

def load_data():
    df_trader = pd.read_csv('historical_trader_data.csv')
    df_trader['Timestamp IST'] = pd.to_datetime(df_trader['Timestamp IST'], format='%d-%m-%Y %H:%M')
    df_trader['date_only'] = df_trader['Timestamp IST'].dt.date
    
    df_sentiment = pd.read_csv('fear_greed_index.csv')
    df_sentiment['date'] = pd.to_datetime(df_sentiment['date']).dt.date
    
    df = pd.merge(df_trader, df_sentiment, left_on='date_only', right_on='date', how='inner')
    return df

def segment_traders(df):
    print("Segmenting traders...")
    trader_stats = df.groupby('Account').agg({
        'Closed PnL': 'sum',
        'Size USD': 'sum',
        'Trade ID': 'count',
        'value': 'mean' # Avg sentiment during their trades
    }).reset_index()
    
    trader_stats.columns = ['Account', 'Total_PnL', 'Total_Volume', 'Trade_Count', 'Avg_Sentiment']
    
    # Define segments
    pnl_q75 = trader_stats['Total_PnL'].quantile(0.9)
    trader_stats['Segment'] = 'Average'
    trader_stats.loc[trader_stats['Total_PnL'] > pnl_q75, 'Segment'] = 'Elite'
    trader_stats.loc[trader_stats['Total_PnL'] < 0, 'Segment'] = 'Loss-making'
    
    print(f"Trader Segments:\n{trader_stats['Segment'].value_counts()}")
    return trader_stats

def analyze_behavior_patterns(df, trader_stats):
    print("Analyzing behavioral patterns...")
    
    # Merge segment back to main df
    df = pd.merge(df, trader_stats[['Account', 'Segment']], on='Account')
    
    # 1. Trading Frequency vs Sentiment
    sentiment_bins = [0, 20, 40, 60, 80, 100]
    sentiment_labels = ['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed']
    df['Sentiment_Bracket'] = pd.cut(df['value'], bins=sentiment_bins, labels=sentiment_labels)
    
    freq_by_segment = df.groupby(['Segment', 'Sentiment_Bracket']).size().unstack()
    freq_by_segment_pct = freq_by_segment.div(freq_by_segment.sum(axis=1), axis=0)
    
    # 2. Contrarian Analysis
    # Buy in Fear, Sell in Greed?
    df['is_contrarian'] = False
    # Contrarian Buy: Buy when sentiment < 30
    df.loc[(df['Side'] == 'BUY') & (df['value'] < 30), 'is_contrarian'] = True
    # Contrarian Sell: Sell when sentiment > 70
    df.loc[(df['Side'] == 'SELL') & (df['value'] > 70), 'is_contrarian'] = True
    
    contrarian_perf = df[df['Closed PnL'] != 0].groupby('is_contrarian')['Closed PnL'].mean()
    print(f"\nAverage PnL - Contrarian vs Trend Following:\n{contrarian_perf}")
    
    return df, freq_by_segment_pct

def generate_report_and_plots(df, trader_stats, freq_pct):
    print("Generating report and plots...")
    
    # Plot 1: Cumulative Ecosystem PnL vs Sentiment
    daily_pnl = df.groupby('date_only').agg({'Closed PnL': 'sum', 'value': 'mean'}).sort_index()
    daily_pnl['Cum_PnL'] = daily_pnl['Closed PnL'].cumsum()
    
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax2 = ax1.twinx()
    
    ax1.plot(daily_pnl.index, daily_pnl['Cum_PnL'], color='g', label='Cumulative PnL')
    ax2.plot(daily_pnl.index, daily_pnl['value'], color='b', alpha=0.3, label='Fear/Greed Index')
    
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Cumulative PnL (USD)', color='g')
    ax2.set_ylabel('Sentiment Value', color='b')
    plt.title('Ecosystem PnL Growth vs Market Sentiment')
    plt.savefig('cum_pnl_vs_sentiment.png')
    
    # Plot 2: Trading Frequency by Segment
    freq_pct.plot(kind='bar', stacked=True, figsize=(10, 6), colormap='RdYlGn')
    plt.title('Trading Activity Distribution by Sentiment Bracket')
    plt.ylabel('Percentage of Trades')
    plt.legend(title='Sentiment', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('trading_activity_by_segment.png')
    
    # Plot 3: Elite Trader Sentiment Preference
    elite_trades = df[df['Segment'] == 'Elite']
    plt.figure(figsize=(10, 6))
    sns.histplot(elite_trades['value'], bins=20, kde=True, color='gold')
    plt.title('Sentiment Distribution of Trades by Elite Traders')
    plt.xlabel('Fear/Greed Value')
    plt.savefig('elite_sentiment_dist.png')

    # Summary Insights
    with open('insights_report.txt', 'w') as f:
        f.write("TRADER BEHAVIOR INSIGHTS REPORT\n")
        f.write("==============================\n\n")
        f.write(f"Total Unique Traders: {len(trader_stats)}\n")
        f.write(f"Elite Traders (Top 10%): {len(trader_stats[trader_stats['Segment'] == 'Elite'])}\n")
        f.write(f"Win Rate of Contrarian Trades: {(df[df['is_contrarian'] & (df['Closed PnL'] != 0)]['Closed PnL'] > 0).mean():.2%}\n")
        f.write(f"Win Rate of Standard Trades: {(df[~df['is_contrarian'] & (df['Closed PnL'] != 0)]['Closed PnL'] > 0).mean():.2%}\n\n")
        f.write("Key Findings:\n")
        f.write("1. Elite traders tend to trade more during [Check Plot] periods.\n")
        f.write("2. Contrarian strategies (trading against extremes) show [Check Stats] win rates.\n")
        f.write("3. The ecosystem PnL reflects [Check Plot] correlation with sentiment peaks.\n")

if __name__ == "__main__":
    df = load_data()
    if not df.empty:
        stats = segment_traders(df)
        df, freq_pct = analyze_behavior_patterns(df, stats)
        generate_report_and_plots(df, stats, freq_pct)
        print("Advanced analysis complete.")
    else:
        print("Data is empty.")
