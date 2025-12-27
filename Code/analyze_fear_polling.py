import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

def analyze_fear_polling(fear_csv="fear_index.csv", polling_csv="polling_data.csv", detrend=False):
    """
    Analyzes the relationship between fear index and polling numbers.
    
    Args:
        fear_csv (str): Path to the yearly fear index CSV.
        polling_csv (str): Path to the monthly polling CSV.
        detrend (bool): If True, applies first-difference detrending to all variables.
        
    Returns:
        tuple: (df_merged, stats_dict)
    """
    # 1. Load Data
    try:
        df_fear = pd.read_csv(fear_csv)
        df_poll = pd.read_csv(polling_csv)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return None, None

    # Helper for robust column detection
    def find_col(df, keywords):
        """Finds the first column containing any of the keywords (case-insensitive)."""
        for col in df.columns:
            col_lower = str(col).lower().replace('\ufeff', '') # Handle BOM if present in string
            for kw in keywords:
                if kw in col_lower:
                    return col
        return None

    # 2. Process Polling Data (Monthly -> Yearly)
    # Validate polling date column
    poll_date_col = find_col(df_poll, ['date', 'time', 'period', 'data']) # Added 'data'
    if not poll_date_col:
        # Fallback to first column
        poll_date_col = df_poll.columns[0]
        print(f"Warning: Could not identify date column in polling data. Using first column '{poll_date_col}'.")
    
    # Handle DD.MM.YY format explicitly if needed, or rely on flexible parser with dayfirst
    df_poll[poll_date_col] = pd.to_datetime(df_poll[poll_date_col], dayfirst=True, errors='coerce')
    
    # Resample to Yearly Mean
    df_poll.set_index(poll_date_col, inplace=True)
    # Explicitly using year-end resampling ('YE') to aggregate monthly polls into a yearly average
    df_poll_yearly = df_poll.resample('YE').mean().reset_index()
    df_poll_yearly['year'] = df_poll_yearly[poll_date_col].dt.year

    # 3. Process Fear Data
    # Validate fear date/year column
    fear_date_col = find_col(df_fear, ['date', 'time'])
    fear_year_col = find_col(df_fear, ['year', 'yr'])
    
    if fear_date_col:
        df_fear[fear_date_col] = pd.to_datetime(df_fear[fear_date_col], errors='coerce')
        df_fear['year'] = df_fear[fear_date_col].dt.year
    elif fear_year_col:
        # Handle 'YY format (e.g. '00)
        def parse_year(x):
            if isinstance(x, str) and x.startswith("'"):
                try:
                    y = int(x.replace("'", ""))
                    return 2000 + y if y < 50 else 1900 + y # Simple pivot
                except ValueError:
                    return pd.NA
            return x

        df_fear['year'] = df_fear[fear_year_col].apply(parse_year)
        # Ensure numeric
        df_fear['year'] = pd.to_numeric(df_fear['year'], errors='coerce')
    else:
        # Fallback: assume first column is year
        print(f"Warning: Could not identify year/date column in fear data. Assuming first column '{df_fear.columns[0]}' is year.")
        df_fear['year'] = pd.to_numeric(df_fear.iloc[:, 0], errors='coerce')

    # Drop invalid years
    df_fear.dropna(subset=['year'], inplace=True)
    df_fear['year'] = df_fear['year'].astype(int)

    # 4. Merge Data
    df_merged = pd.merge(df_poll_yearly, df_fear, on='year', how='inner')
    
    # Identify Data Columns
    # Fear Index
    fear_col = find_col(df_merged, ['fear', 'index', 'composite', 'level']) # Added 'level'
    if not fear_col:
        print("Error: Could not identify 'fear index' column in the merged data. Aborting.")
        return None, None

    # Polling Columns
    afd_col = find_col(df_merged, ['afd', 'alternative'])
    linke_col = find_col(df_merged, ['linke', 'left'])
    populist_direct_col = find_col(df_merged, ['populist']) # Direct column
    fdp_col = find_col(df_merged, ['fdp', 'free'])
    
    # Calculate Populist Combined (AfD + Die Linke OR use direct column)
    populist_col = 'populist_combined'
    
    if populist_direct_col:
        print(f"Found direct populist column: '{populist_direct_col}'. Using it.")
        df_merged[populist_col] = df_merged[populist_direct_col]
    elif afd_col or linke_col:
        # Initialize with 0
        df_merged[populist_col] = 0.0
        if afd_col:
            df_merged[populist_col] += df_merged[afd_col].fillna(0)
        else:
            print("Warning: AfD column not found.")
            
        if linke_col:
            df_merged[populist_col] += df_merged[linke_col].fillna(0)
        else:
            print("Warning: Die Linke column not found.")
    else:
        print("Error: Could not find columns for AfD, Die Linke, or Populist. Aborting.")
        return None, None

    # 5. Detrending (Optional)
    if detrend:
        print("Applying detrending (first difference)...")
        # Diff relevant columns
        cols_to_diff = [fear_col, populist_col]
        if fdp_col:
            cols_to_diff.append(fdp_col)
            
        for c in cols_to_diff:
            df_merged[c] = df_merged[c].diff()
            
        # Drop the first row which is now NaN
        df_merged.dropna(subset=cols_to_diff, inplace=True)
        
        # Update plotting labels
        xlabel = "Change in Fear Index (Year-on-Year)"
        ylabel = "Change in Polling % (Year-on-Year)"
        title_suffix = "(Detrended)"
    else:
        xlabel = "Fear Index (Yearly)"
        ylabel = "Polling % (Yearly Average)"
        title_suffix = "(Levels)"

    if df_merged.empty:
        print("No data remaining after processing (and optional detrending).")
        return None, None

    print(f"Analyzing {len(df_merged)} years of overlapping data from {df_merged['year'].min()} to {df_merged['year'].max()}")

    # 6. Visualization - Flourish Style Upgrade
    # ----------------------------------------
    
    # 1. Output Quality & Resolution managed via savefig
    # 2. Typography & Aesthetics
    plt.rcParams['font.family'] = ['Inter', 'Fira Sans', 'Roboto', 'Helvetica Neue', 'Arial', 'sans-serif']
    plt.rcParams['font.size'] = 12
    
    # 3. Color Scheme
    POPULIST_COLOR = '#7B1E3C' # Deep burgundy
    FDP_COLOR = '#F2C14E'      # Golden yellow
    
    # 4. Marker Styling
    marker_style_pop = dict(s=120, edgecolor='white', linewidth=0.5, alpha=0.8)
    marker_style_fdp = dict(s=120, edgecolor='white', linewidth=0.5, alpha=0.8)
    
    # 5. Regression Lines
    line_style_pop = dict(color=POPULIST_COLOR, linestyle='--', linewidth=2.5)
    line_style_fdp = dict(color=FDP_COLOR, linestyle='-.', linewidth=2.0)

    # Setup Plot
    fig, ax = plt.subplots(figsize=(14, 9)) # Full-width, visual balance
    
    # Background Styling
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_linewidth(0.8)
    ax.spines['left'].set_linewidth(0.8)
    ax.spines['bottom'].set_color('#333333')
    ax.spines['left'].set_color('#333333')
    
    # Elegant gridlines
    ax.grid(True, which='major', axis='both', linestyle='-', linewidth=0.4, color='#E0E0E0', alpha=0.6)
    ax.set_axisbelow(True)

    stats_dict = {}

    def plot_series(target_col, label, color, marker, m_style, l_style):
        if target_col not in df_merged.columns: return
        
        # Calculate Stats First
        slope, intercept, r_val, p_val, std_err = stats.linregress(df_merged[fear_col], df_merged[target_col])
        stats_dict[label] = {
            'slope': slope, 'intercept': intercept, 
            'r_squared': r_val**2, 'p_value': p_val
        }
        df_merged[f"{target_col}_pred"] = intercept + slope * df_merged[fear_col]
        
        # 1. Plot Custom Confidence Interval (as filled area)
        # Using seaborn regplot just for the calculation is easy, but we want custom styling.
        # Let's let sns do the heavy lifting but customize the artists.
        
        # Plot Regression Line and CIs
        reg = sns.regplot(
            data=df_merged, x=fear_col, y=target_col,
            scatter=False, # Don't plot scatter yet
            ci=95,
            line_kws=l_style,
            ax=ax,
            label=f"{label} trend (R²={r_val**2:.2f}, p={p_val:.3f})"
        )
        
        # Customize the last created PolyCollection (the CI band)
        # It's usually the last added collection unless scatter was true
        if ax.collections:
            ci_poly = ax.collections[-1]
            ci_poly.set_alpha(0.12) # Translucent overlay
            ci_poly.set_facecolor(color)
            ci_poly.set_edgecolor('none')

        # 2. Plot Markers Manually (for full control)
        ax.scatter(
            df_merged[fear_col], df_merged[target_col], 
            c=color, marker=marker, 
            label=label, 
            **m_style
        )
        
        # 3. Annotations (Small, faded grey, offset)
        for i, row in df_merged.iterrows():
            ax.annotate(
                str(int(row['year'])), 
                (row[fear_col], row[target_col]),
                xytext=(0, 7), textcoords='offset points',
                fontsize=8, color='#555555',
                ha='center', va='bottom',
                alpha=0.9
            )

    # Execute Plots
    plot_series(populist_col, 'Populist (AfD + Linke)', POPULIST_COLOR, 'o', marker_style_pop, line_style_pop)
    if fdp_col:
        plot_series(fdp_col, 'FDP', FDP_COLOR, 's', marker_style_fdp, line_style_fdp)

    # Titles and Labels (Typography Hierarchy)
    suptitle_text = f"Correlation: Fear Index vs. Party Support {title_suffix}"
    subtitle_text = "Year-on-year change in data" if detrend else "Yearly polling averages vs Fear Index"

    plt.suptitle(suptitle_text, fontsize=20, fontweight='bold', x=0.045, y=0.98, ha='left', fontname='sans-serif')
    plt.title(subtitle_text, fontsize=12, color='#666666', x=0.0, y=1.01, ha='left')

    ax.set_xlabel(xlabel, fontsize=14, fontweight='medium', labelpad=12)
    ax.set_ylabel(ylabel, fontsize=14, fontweight='medium', labelpad=12)

    # Tick Labels
    ax.tick_params(axis='both', which='major', labelsize=12, color='#CCCCCC')

    # Legend
    legend = ax.legend(
        loc='upper left', bbox_to_anchor=(0.0, -0.15), ncol=2,
        fontsize=12, frameon=True, fancybox=False, edgecolor='none'
    )
    legend.get_frame().set_facecolor('#F9F9F9')

    # Spacing and Save
    plt.tight_layout(pad=2.0)
    plt.subplots_adjust(top=0.88, bottom=0.20) # Breathing room for title/legend
    
    # Export
    output_png = "figure_flourish_style.png"
    output_svg = "figure_flourish_style.svg"
    
    plt.savefig(output_png, dpi=300, bbox_inches='tight')
    plt.savefig(output_svg, format='svg', bbox_inches='tight')
    
    print(f"Visualization saved to {output_png} (300 DPI) and {output_svg}")

    return df_merged, stats_dict

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze Fear Index vs Polling Data.')
    parser.add_argument('fear_csv', nargs='?', default='fear_index.csv', help='Path to yearly fear index CSV')
    parser.add_argument('polling_csv', nargs='?', default='polling_data.csv', help='Path to monthly polling CSV')
    parser.add_argument('--detrend', action='store_true', help='Apply first-difference detrending')
    
    args = parser.parse_args()
    
    analyze_fear_polling(args.fear_csv, args.polling_csv, args.detrend)
