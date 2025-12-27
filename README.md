# PROJECT FEAR: Fear Index & Political Polling Analysis

A data analysis project examining the correlation between public fear levels and political party support in Germany (2000-2025), with focus on populist parties and voter flow patterns.

## Overview

This project analyzes the relationship between Germany's fear index and political party polling data over a 25-year period. It includes statistical analysis, detrending methods, and visualization of voter flow patterns during the 2025 election.

## Project Structure

```
PROJECT FEAR/
├── Code/                    # Python analysis scripts
│   ├── analyze_fear_polling.py    # Main correlation analysis
│   └── generate_sankey.py         # Voter flow visualization
├── Data/                    # Source and processed data
│   ├── fearindex.csv              # Yearly fear levels (2000-2024)
│   ├── pollingparties.csv         # Monthly polling data
│   ├── voter_flow.csv             # 2025 election voter flows
│   ├── flourish_export.csv        # Processed data for Flourish
│   ├── flourish_full_data.csv     # Comprehensive dataset
│   └── flourish_tidy.csv          # Long-format data
└── Visual Exports/          # Generated visualizations
    ├── figure_flourish_style.png  # Main analysis (PNG)
    ├── figure_flourish_style.svg  # Main analysis (SVG)
    ├── sankey_fdp_flows.png       # Voter flow diagram
    └── fear_vs_parties_detrended.png  # Detrended analysis
```

## Features

### Analysis Scripts

#### `analyze_fear_polling.py`
- Loads yearly fear index and monthly polling data
- Resamples monthly polling to yearly averages
- Calculates populist party support (AfD + Die Linke combined)
- Performs detrending using first-difference method
- Generates regression analysis with 95% confidence intervals
- Produces publication-quality Flourish-style visualizations
- Exports processed data to CSV formats

#### `generate_sankey.py`
- Creates interactive Sankey diagrams showing voter flow patterns
- Visualizes FDP voter redistribution in 2025 election
- Color-coded by German political parties
- Exports both HTML (interactive) and PNG (static) formats

## Data Sources

### Input Data
- **fearindex.csv**: Annual fear index scores (2000-2024)
  - Source: [Statista - Anxiety level in Germany](https://www.statista.com/statistics/1358465/anxiety-level-germany/)
- **pollingparties.csv**: Monthly polling percentages for German parties (2000-2025)
  - Source: [INFRATEST DIMAP - Sonntagsfrage](https://www.infratest-dimap.de/umfragen-analysen/bundesweit/sonntagsfrage/)
- **voter_flow.csv**: Voter movement data from FDP to other parties (2025)
  - Source: INFRATEST DIMAP

### Processed Data
- **flourish_export.csv**: Cleaned yearly data with regression predictions
- **flourish_full_data.csv**: Complete dataset with all variables and year-over-year changes
- **flourish_tidy.csv**: Long-format data optimized for visualization platforms

## Visualizations

All visualizations are exported in high-resolution formats suitable for publication:
- **PNG**: 300 DPI for digital publication
- **SVG**: Vector format for print media
- **HTML**: Interactive Sankey diagrams (Plotly)

## Requirements

### Python Dependencies
```
pandas
numpy
matplotlib
seaborn
scipy
plotly
kaleido  # Optional: for static Sankey exports
```

Install all dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Run Fear Index Analysis
```bash
python Code/analyze_fear_polling.py
```

Outputs:
- `Visual Exports/figure_flourish_style.png`
- `Visual Exports/figure_flourish_style.svg`
- `Data/flourish_export.csv`

### Generate Sankey Diagram
```bash
python Code/generate_sankey.py
```

Outputs:
- `Visual Exports/sankey_fdp_flows.html` (interactive)
- `Visual Exports/sankey_fdp_flows.png` (static)

## Methodology

### Statistical Analysis
- **Detrending**: First-difference method to remove time trends
- **Correlation**: Pearson correlation between fear levels and party support
- **Regression**: Linear regression with 95% confidence intervals
- **Resampling**: Monthly polling aggregated to yearly averages

### Visualization Style
- Flourish-compatible color schemes
- High DPI for publication quality
- Multiple export formats (PNG, SVG, HTML)
- Professional styling with grid and annotations

## Results

The analysis examines:
1. Correlation between fear index and populist party support (AfD + Die Linke)
2. Relationship between fear levels and FDP polling
3. Detrended relationships using first-difference method
4. Voter flow patterns showing FDP voter redistribution in 2025

## License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2025 Kasper R. Kripalani

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Author

**Kasper R. Kripalani**

## Citation

If you use this code or data in your research, please cite:

```bibtex
@misc{kripalani2025fear,
  author = {Kripalani, Kasper R.},
  title = {PROJECT FEAR: Fear Index and Political Polling Analysis in Germany (2000-2025)},
  year = {2025},
  publisher = {GitHub},
  howpublished = {\url{https://github.com/kasperkripalani1/PROJECT-FEAR}},
  note = {Accessed: [Date]}
}
```

Or in APA format:
```
Kripalani, K. R. (2025). PROJECT FEAR: Fear Index and Political Polling Analysis in Germany (2000-2025).
GitHub. https://github.com/kasperkripalani1/PROJECT-FEAR
```

## Acknowledgments

Data sources:
- Fear Index: Statista - [Anxiety level in Germany (2000-2024)](https://www.statista.com/statistics/1358465/anxiety-level-germany/)
- Political polling data: [INFRATEST DIMAP - Sonntagsfrage (2000-2025)](https://www.infratest-dimap.de/umfragen-analysen/bundesweit/sonntagsfrage/)
- Election voter flow statistics: INFRATEST DIMAP
