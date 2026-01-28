import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set visualization style
sns.set_theme(style="whitegrid")

def load_and_clean_data():
    print("Loading data...")
    # Load Trader Data
    df_trader = pd.read_csv('historical_trader_data.csv')
    # Convert Timestamp IST to datetime
    # Format appears to be DD-MM-YYYY HH:MM
    df_trader['Timestamp IST'] = pd.to_datetime(df_trader['Timestamp IST'], format='%d-%m-%Y %H:%M')
    df_trader['date_only'] = df_trader['Timestamp IST'].dt.date
    
    # Load Sentiment Data
    df_sentiment = pd.read_csv('fear_greed_index.csv')
    df_sentiment['date'] = pd.to_datetime(df_sentiment['date']).dt.date
    
    print(f"Trader Data Range: {df_trader['Timestamp IST'].min()} to {df_trader['Timestamp IST'].max()}")
    print(f"Sentiment Data Range: {df_sentiment['date'].min()} to {df_sentiment['date'].max()}")
    
    # Merge Data
    print("Merging datasets...")
    df_merged = pd.merge(df_trader, df_sentiment, left_on='date_only', right_on='date', how='inner')
    
    print(f"Merged Data Shape: {df_merged.shape}")
    return df_merged

def analyze_performance_by_sentiment(df):
    print("Analyzing performance by sentiment...")
    # Group by classification and calculate metrics
    sentiment_perf = df.groupby('classification').agg({
        'Closed PnL': ['mean', 'sum', 'count'],
        'Size USD': 'mean'
    }).reset_index()
    
    sentiment_perf.columns = ['Sentiment', 'Avg PnL', 'Total PnL', 'Trade Count', 'Avg Size USD']
    
    # Calculate Win Rate (PnL > 0)
    # We only care about closed trades for PnL analysis
    df_closed = df[df['Closed PnL'] != 0].copy()
    win_rates = df_closed.groupby('classification').apply(lambda x: (x['Closed PnL'] > 0).mean()).reset_index()
    win_rates.columns = ['classification', 'Win Rate']
    
    sentiment_perf = pd.merge(sentiment_perf, win_rates, left_on='Sentiment', right_on='classification').drop('classification', axis=1)
    
    print("\nPerformance by Sentiment Classification:")
    print(sentiment_perf)
    
    return sentiment_perf

def plot_insights(df, sentiment_perf):
    print("Generating plots...")
    
    # 1. PnL Distribution by Sentiment
    plt.figure(figsize=(10, 6))
    sns.barplot(data=sentiment_perf, x='Sentiment', y='Avg PnL', order=['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed'])
    plt.title('Average Closed PnL by Market Sentiment')
    plt.savefig('avg_pnl_by_sentiment.png')
    
    # 2. Win Rate by Sentiment
    plt.figure(figsize=(10, 6))
    sns.barplot(data=sentiment_perf, x='Sentiment', y='Win Rate', order=['Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed'])
    plt.title('Win Rate by Market Sentiment')
    plt.savefig('win_rate_by_sentiment.png')
    
    # 3. Trade Volume vs Sentiment Value
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='value', y='Size USD', alpha=0.1)
    plt.title('Trade Size (USD) vs Fear/Greed Value')
    plt.savefig('size_vs_sentiment.png')

if __name__ == "__main__":
    df_merged = load_and_clean_data()
    if not df_merged.empty:
        sentiment_perf = analyze_performance_by_sentiment(df_merged)
        plot_insights(df_merged, sentiment_perf)
        print("\nAnalysis complete. Visualizations saved.")
    else:
        print("Merged dataset is empty. Check date ranges.")
