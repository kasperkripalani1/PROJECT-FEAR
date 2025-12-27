import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

def generate_matplotlib_sankey(df, color_map):
    """
    Generate a static Sankey-style diagram using matplotlib with numerical labels.
    This creates a simplified flow diagram with clear labels and values.
    """
    # Set font parameters matching Flourish style
    plt.rcParams['font.family'] = ['Inter', 'Fira Sans', 'Roboto', 'Helvetica Neue', 'Arial', 'sans-serif']
    plt.rcParams['font.size'] = 12

    # Sort by value descending
    df_sorted = df.sort_values('value', ascending=False).reset_index(drop=True)

    # Create figure
    fig, ax = plt.subplots(figsize=(14, 9))
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')

    # Hide axes
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')

    # Title and subtitle with proper spacing
    fig.text(0.045, 0.98, "Where past voters of the FDP went (Federal Election 2025)",
             fontsize=20, fontweight='bold', ha='left', va='top')
    fig.text(0.045, 0.93, "Voter flow patterns from FDP to other parties",
             fontsize=12, color='#666666', ha='left', va='top')

    # Source caption
    fig.text(0.045, 0.02, "Source: INFRATEST DIMAP",
             fontsize=11, color='#888888', ha='left', va='bottom')

    # Calculate positions
    source_x = 1.5
    target_x = 8.5

    total_value = df_sorted['value'].sum()

    # Calculate target heights and positions
    target_heights = []
    target_positions = []
    spacing = 0.3
    max_total_height = 7.0  # Maximum height for all boxes combined

    # Calculate heights proportional to values
    for idx, row in df_sorted.iterrows():
        height = (row['value'] / total_value) * max_total_height
        target_heights.append(height)

    # Total height including spacing
    total_target_height = sum(target_heights) + spacing * (len(target_heights) - 1)

    # Position targets from top to bottom, centered
    start_y = 5 + total_target_height / 2
    current_y = start_y
    for height in target_heights:
        y_center = current_y - height / 2
        target_positions.append(y_center)
        current_y -= (height + spacing)

    # Source (FDP) box should have same total height as all targets combined
    source_height = total_target_height
    source_y = 5  # Center position

    # Draw FDP source box
    fdp_color = color_map.get('FDP', '#F2C14E')
    source_rect = mpatches.Rectangle((source_x - 0.15, source_y - source_height/2),
                                      0.3, source_height,
                                      facecolor=fdp_color, edgecolor='white',
                                      linewidth=2, zorder=10)
    ax.add_patch(source_rect)

    # Label FDP
    ax.text(source_x - 0.6, source_y, 'FDP', fontsize=14, fontweight='bold',
            ha='right', va='center')

    # Draw flows and target boxes
    # Calculate cumulative heights for proper flow positioning from source
    cumulative_heights = []
    cumulative = 0
    for height in target_heights:
        cumulative_heights.append(cumulative)
        cumulative += height + spacing

    for idx, row in df_sorted.iterrows():
        target = row['target']
        value = row['value']
        target_y = target_positions[idx]
        target_height = target_heights[idx]

        # Get color
        target_color = color_map.get(target, '#888888')

        # Calculate flow position on source box
        # Flow should connect from proportional section of source to target
        if idx == 0:
            flow_top_source = source_y + source_height/2
        else:
            flow_top_source = source_y + source_height/2 - cumulative_heights[idx]

        if idx == len(df_sorted) - 1:
            flow_bottom_source = source_y - source_height/2
        else:
            flow_bottom_source = source_y + source_height/2 - (cumulative_heights[idx] + target_height)

        # Draw flow (polygon from source to target)
        flow_polygon = plt.Polygon([
            (source_x + 0.15, flow_top_source),
            (target_x - 0.15, target_y + target_height/2),
            (target_x - 0.15, target_y - target_height/2),
            (source_x + 0.15, flow_bottom_source)
        ], facecolor=target_color, alpha=0.3, edgecolor='none', zorder=1)
        ax.add_patch(flow_polygon)

        # Draw target box
        target_rect = mpatches.Rectangle((target_x - 0.15, target_y - target_height/2),
                                          0.3, target_height,
                                          facecolor=target_color, edgecolor='white',
                                          linewidth=2, zorder=10)
        ax.add_patch(target_rect)

        # Label target party
        ax.text(target_x + 0.6, target_y, target, fontsize=13, fontweight='bold',
                ha='left', va='center')

        # Add value label on the correct flow path
        # Calculate the actual midpoint of this specific flow
        flow_mid_y_source = (flow_top_source + flow_bottom_source) / 2
        flow_mid_y_target = target_y

        # Position label at the middle of the flow (horizontally and vertically on the flow line)
        mid_x = (source_x + target_x) / 2
        mid_y = (flow_mid_y_source + flow_mid_y_target) / 2

        # Format the value with thousands separator
        value_text = f"{value:,.0f}"
        ax.text(mid_x, mid_y, value_text, fontsize=11, fontweight='bold',
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                         edgecolor='none', alpha=0.9), zorder=5)

    # Save with high DPI
    plt.tight_layout()
    plt.savefig("sankey_fdp_flows.png", dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig("sankey_fdp_flows.svg", format='svg', bbox_inches='tight', facecolor='white')
    plt.close()

    print("Saved sankey_fdp_flows.png (300 DPI)")
    print("Saved sankey_fdp_flows.svg")

def generate_sankey(csv_path='voter_flow.csv'):
    """
    Reads a CSV file with flow data and generates a Flourish-style Sankey diagram
    with numerical values displayed on the flows.
    """
    print(f"Reading data from {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: {csv_path} not found. Please ensure the file exists.")
        return

    # Check for required columns
    required_cols = {'source', 'target', 'value'}
    if not required_cols.issubset(df.columns):
        print(f"Error: CSV must contain columns {required_cols}")
        return

    # Sort data by value descending to ensure larger flows are on top/first
    df = df.sort_values(by='value', ascending=False)

    # Define Color Palette - Flourish Style
    # Matching the analyze_fear_polling.py color scheme where applicable
    color_map = {
        'FDP': '#F2C14E',      # Golden yellow (matching main analysis)
        'CDU/CSU': '#2B2B2B',  # Dark charcoal
        'AFD': '#59A7E6',      # Light blue
        'AfD': '#59A7E6',      # Handle potential case variations
        'BSW': '#993F4D',      # Dark magenta
        'Greens': '#60AF35',   # Green
        'Gruene': '#60AF35',
        'Grüne': '#60AF35',
        'SPD': '#CE2B2B',      # Red
        'Die Linke': '#B030B0',
        'Linke': '#B030B0',
        'The Left': '#B030B0'
    }

    # Prepare Nodes
    # We need a unique list of all labels (sources + targets)
    all_nodes = list(pd.concat([df['source'], df['target']]).unique())
    
    # Sort nodes if you want a specific order, but typically we want Source on left (index 0)
    # and targets sorted by weight. Since we sorted df by value, targets appearing in order 
    # of first appearance in the concatenated list should be roughly sorted by size if we are careful.
    # However, for a clean left-to-right, we want FDP first.
    
    # Ensure FDP is index 0 if present
    if 'FDP' in all_nodes:
        all_nodes.remove('FDP')
        all_nodes.insert(0, 'FDP')
    
    # Create mapping from label to index
    node_indices = {label: i for i, label in enumerate(all_nodes)}
    
    # Generate Node Colors
    node_colors = [color_map.get(label, '#888888') for label in all_nodes]
    
    # Prepare Links
    source_indices = df['source'].map(node_indices).tolist()
    target_indices = df['target'].map(node_indices).tolist()
    values = df['value'].tolist()
    
    # Link colors: use the source color but slightly transparent for the flow?
    # Or gradient? Plotly supports gradients in some versions, but standard solid with alpha is safer for readability.
    # User requested: "Optionally adding slight color gradients from source to target" 
    # Actually, mimicking Flourish usually means the link takes the color of the source or target.
    # Let's make links semi-transparent version of TARGET color to differentiate flows clearly, 
    # or Source color. Given FDP is the single source, using Target colors for flows helps distinguish them.
    
    link_colors = []
    for target_label in df['target']:
        base_color = color_map.get(target_label, '#888888')
        # Add opacity to hex color if simple hex
        if base_color.startswith('#') and len(base_color) == 7:
             # Convert hex to rgba with 0.6 opacity
             r = int(base_color[1:3], 16)
             g = int(base_color[3:5], 16)
             b = int(base_color[5:7], 16)
             link_colors.append(f'rgba({r},{g},{b},0.6)')
        else:
            link_colors.append(base_color)

    # Create custom labels with values for links
    link_labels = [f"{val:,.0f}" for val in values]

    # Define plotting data
    fig = go.Figure(data=[go.Sankey(
        arrangement='snap', # Snap nodes to grid
        node=dict(
            pad=20,
            thickness=25,
            line=dict(color="white", width=1.0), # Cleaner border
            label=all_nodes,
            color=node_colors,
            # Enhanced label styling
            x=[0.05 if x == 0 else 0.95 for x, _ in enumerate(all_nodes)], # Force FDP left, others right
            y=None # Let auto-layout handle vertical sorting based on value
        ),
        link=dict(
            source=source_indices,
            target=target_indices,
            value=values,
            color=link_colors,
            label=link_labels,  # Add value labels to links
            # Improve hover info
            hovertemplate='<b>%{source.label}</b> → <b>%{target.label}</b><br>Voters: %{value:,.0f}<extra></extra>'
        ),
        textfont=dict(size=12, family="Inter, Fira Sans, Roboto, Helvetica Neue, Arial, sans-serif", color='#333333')
    )])

    # Update Layout for Flourish-Style Typography
    fig.update_layout(
        title={
            'text': "Where past voters of the FDP went (Federal Election 2025)",
            'y': 0.96,
            'x': 0.02,
            'xanchor': 'left',
            'yanchor': 'top',
            'font': dict(size=20, family="Inter, Fira Sans, Roboto, Helvetica Neue, Arial, sans-serif",
                        color="#000000", weight='bold')
        },
        font=dict(size=14, family="Inter, Fira Sans, Roboto, Helvetica Neue, Arial, sans-serif"),
        paper_bgcolor='white',
        plot_bgcolor='white',
        margin=dict(t=120, b=80, l=80, r=80),

        # Enhanced annotations with subtitle and caption
        annotations=[
            dict(
                x=0.02,
                y=0.92,
                xref='paper',
                yref='paper',
                text="Voter flow patterns from FDP to other parties",
                showarrow=False,
                font=dict(size=12, color="#666666", family="Inter, Fira Sans, Roboto, Helvetica Neue, Arial, sans-serif"),
                xanchor='left'
            ),
            dict(
                x=0,
                y=-0.08,
                xref='paper',
                yref='paper',
                text="Source: INFRATEST DIMAP",
                showarrow=False,
                font=dict(size=11, color="#888888", family="Inter, Fira Sans, Roboto, Helvetica Neue, Arial, sans-serif")
            )
        ]
    )
    
    print("Generating interactive HTML...")
    fig.write_html("sankey_fdp_flows.html")
    print("Saved sankey_fdp_flows.html")

    # Generate static PNG using matplotlib (direct, no Chrome needed)
    print("Generating static PNG with matplotlib...")
    generate_matplotlib_sankey(df, color_map)

    print("Attempting to generate Plotly static exports (requires kaleido/Chrome)...")
    try:
        # High resolution for publication quality (300 DPI equivalent)
        fig.write_image("sankey_fdp_flows_plotly.png", scale=3, width=1400, height=900)
        print("Saved sankey_fdp_flows_plotly.png (300 DPI)")

        # Also save SVG for vector graphics
        fig.write_image("sankey_fdp_flows_plotly.svg", width=1400, height=900)
        print("Saved sankey_fdp_flows_plotly.svg")
    except Exception as e:
        print(f"Could not save Plotly static images (skipping): {e}")

if __name__ == "__main__":
    import sys
    import argparse

    parser = argparse.ArgumentParser(description='Generate Sankey diagram for voter flow data.')
    parser.add_argument('csv_path', nargs='?', default='Data/voter_flow.csv',
                       help='Path to voter flow CSV file')

    args = parser.parse_args()
    generate_sankey(args.csv_path)
