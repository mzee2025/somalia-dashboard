"""
Dashboard Visualization Module
Creates interactive visualizations using Plotly
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import pandas as pd
import numpy as np


class DashboardVisualizer:
    """Create interactive dashboard visualizations"""
    
    def __init__(self, quality_report, df):
        self.quality_report = quality_report
        self.df = df
        self.colors = {
            'primary': '#2E86AB',
            'success': '#06A77D',
            'warning': '#F77F00',
            'danger': '#D62828',
            'info': '#4ECDC4',
            'secondary': '#95A3B3'
        }
    
    def create_summary_cards(self):
        """Create summary statistics cards"""
        total_records = len(self.df)
        duplicates = self.quality_report.get('duplicates', {}).get('count', 0)
        duration_issues = self.quality_report.get('duration_issues', {}).get('total_flagged', 0)
        incomplete = self.quality_report.get('incomplete', {}).get('count', 0)
        
        # Calculate overall data quality score
        issues = duplicates + duration_issues + incomplete
        quality_score = max(0, 100 - (issues / total_records * 100)) if total_records > 0 else 0
        
        return {
            'total_records': total_records,
            'duplicates': duplicates,
            'duration_issues': duration_issues,
            'incomplete': incomplete,
            'quality_score': quality_score
        }
    
    def plot_daily_trends(self):
        """Create daily submission trends plot"""
        daily_data = self.quality_report.get('daily_trends', pd.DataFrame())
        
        if daily_data.empty:
            return go.Figure()
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=daily_data['date'],
            y=daily_data['submissions'],
            mode='lines+markers',
            name='Daily Submissions',
            line=dict(color=self.colors['primary'], width=3),
            marker=dict(size=8, color=self.colors['primary']),
            fill='tozeroy',
            fillcolor='rgba(46, 134, 171, 0.2)'
        ))
        
        # Add moving average
        if len(daily_data) >= 3:
            daily_data['ma'] = daily_data['submissions'].rolling(window=3, center=True).mean()
            fig.add_trace(go.Scatter(
                x=daily_data['date'],
                y=daily_data['ma'],
                mode='lines',
                name='3-Day Average',
                line=dict(color=self.colors['warning'], width=2, dash='dash')
            ))
        
        fig.update_layout(
            title='Daily Submission Trends',
            xaxis_title='Date',
            yaxis_title='Number of Submissions',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def plot_completion_by_district(self):
        """Create district completion rate plot"""
        completion_data = self.quality_report.get('completion_by_district', pd.DataFrame())
        
        if completion_data.empty:
            return go.Figure()
        
        # Sort by completion rate
        completion_data = completion_data.sort_values('completion_rate', ascending=True)
        
        # Color code based on completion rate
        colors = [self.colors['danger'] if x < 70 else 
                 self.colors['warning'] if x < 85 else 
                 self.colors['success'] for x in completion_data['completion_rate']]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            y=completion_data['district'],
            x=completion_data['completion_rate'],
            orientation='h',
            marker=dict(color=colors),
            text=completion_data['completion_rate'].round(1).astype(str) + '%',
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>' +
                         'Completion Rate: %{x:.1f}%<br>' +
                         'Complete: %{customdata[0]}<br>' +
                         'Total: %{customdata[1]}<extra></extra>',
            customdata=completion_data[['complete_submissions', 'total_submissions']]
        ))
        
        fig.update_layout(
            title='Completion Rates by District',
            xaxis_title='Completion Rate (%)',
            yaxis_title='District',
            xaxis=dict(range=[0, 105]),
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def plot_duration_distribution(self):
        """Create duration distribution plot"""
        if 'duration_minutes' not in self.df.columns:
            return go.Figure()
        
        df_clean = self.df[self.df['duration_minutes'].notna()]
        
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=df_clean['duration_minutes'],
            nbinsx=30,
            name='Duration Distribution',
            marker=dict(color=self.colors['info'], opacity=0.7)
        ))
        
        # Add vertical lines for thresholds
        fig.add_vline(x=50, line_dash="dash", line_color=self.colors['warning'],
                     annotation_text="Min (50 min)")
        fig.add_vline(x=120, line_dash="dash", line_color=self.colors['danger'],
                     annotation_text="Max (120 min)")
        
        fig.update_layout(
            title='Interview Duration Distribution',
            xaxis_title='Duration (minutes)',
            yaxis_title='Frequency',
            template='plotly_white',
            height=400,
            showlegend=True
        )
        
        return fig
    
    def plot_enumerator_performance(self):
        """Create enumerator performance comparison"""
        if 'enumerator_name' not in self.df.columns:
            return go.Figure()
        
        enum_stats = []
        
        for enum in self.df['enumerator_name'].unique():
            if pd.isna(enum):
                continue
            
            enum_data = self.df[self.df['enumerator_name'] == enum]
            total = len(enum_data)
            
            # Calculate metrics
            missing_count = self.quality_report.get('missing_values', {}).get(enum, {}).get('total_missing', 0)
            incomplete_count = 0
            if not self.quality_report.get('incomplete', {}).get('data', pd.DataFrame()).empty:
                incomplete_count = len(self.quality_report['incomplete']['data'][
                    self.quality_report['incomplete']['data']['enumerator_name'] == enum
                ])
            
            enum_stats.append({
                'enumerator': enum,
                'total_submissions': total,
                'missing_values': missing_count,
                'incomplete_records': incomplete_count,
                'quality_score': max(0, 100 - ((missing_count + incomplete_count * 5) / total * 10))
            })
        
        enum_df = pd.DataFrame(enum_stats).sort_values('quality_score', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Submissions by Enumerator', 'Quality Score by Enumerator'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Submissions
        fig.add_trace(
            go.Bar(
                x=enum_df['enumerator'],
                y=enum_df['total_submissions'],
                name='Submissions',
                marker=dict(color=self.colors['primary'])
            ),
            row=1, col=1
        )
        
        # Quality scores
        colors = [self.colors['danger'] if x < 70 else 
                 self.colors['warning'] if x < 85 else 
                 self.colors['success'] for x in enum_df['quality_score']]
        
        fig.add_trace(
            go.Bar(
                x=enum_df['enumerator'],
                y=enum_df['quality_score'],
                name='Quality Score',
                marker=dict(color=colors)
            ),
            row=1, col=2
        )
        
        fig.update_xaxes(tickangle=-45, row=1, col=1)
        fig.update_xaxes(tickangle=-45, row=1, col=2)
        fig.update_yaxes(title_text="Count", row=1, col=1)
        fig.update_yaxes(title_text="Score", row=1, col=2)
        
        fig.update_layout(
            title='Enumerator Performance Overview',
            showlegend=False,
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def plot_issues_breakdown(self):
        """Create issues breakdown pie chart"""
        issues = {
            'Duplicates': self.quality_report.get('duplicates', {}).get('count', 0),
            'Duration Issues': self.quality_report.get('duration_issues', {}).get('total_flagged', 0),
            'Incomplete Records': self.quality_report.get('incomplete', {}).get('count', 0)
        }
        
        # Filter out zero values
        issues = {k: v for k, v in issues.items() if v > 0}
        
        if not issues:
            return go.Figure()
        
        fig = go.Figure(data=[go.Pie(
            labels=list(issues.keys()),
            values=list(issues.values()),
            hole=0.4,
            marker=dict(colors=[self.colors['warning'], self.colors['danger'], self.colors['secondary']])
        )])
        
        fig.update_layout(
            title='Data Quality Issues Breakdown',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def plot_missing_values_heatmap(self):
        """Create missing values heatmap by enumerator"""
        missing_data = self.quality_report.get('missing_values', {})
        
        if not missing_data:
            return go.Figure()
        
        # Prepare data for heatmap
        enumerators = []
        fields = set()
        
        for enum, data in missing_data.items():
            enumerators.append(enum)
            fields.update(data['missing_by_field'].keys())
        
        fields = sorted(list(fields))
        
        # Create matrix
        matrix = []
        for enum in enumerators:
            row = []
            for field in fields:
                count = missing_data[enum]['missing_by_field'].get(field, {}).get('count', 0)
                row.append(count)
            matrix.append(row)
        
        fig = go.Figure(data=go.Heatmap(
            z=matrix,
            x=fields,
            y=enumerators,
            colorscale='Reds',
            text=matrix,
            texttemplate='%{text}',
            textfont={"size": 10},
            colorbar=dict(title="Missing<br>Count")
        ))
        
        fig.update_layout(
            title='Missing Values by Enumerator and Field',
            xaxis_title='Fields',
            yaxis_title='Enumerator',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def create_full_dashboard(self):
        """Create complete dashboard with all visualizations"""
        summary = self.create_summary_cards()
        
        # Create main dashboard HTML
        html_parts = [
            self._create_header(),
            self._create_summary_section(summary),
            self._create_visualization_section(),
            self._create_detailed_tables_section(),
            self._create_footer()
        ]
        
        return '\n'.join(html_parts)
    
    def _create_header(self):
        """Create dashboard header"""
        return """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Somalia Data Quality Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            background: white;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .header h1 {
            color: #2E86AB;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .header p { color: #666; font-size: 1.1em; }
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }
        .card:hover { transform: translateY(-5px); }
        .card-title {
            font-size: 0.9em;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .card-value {
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .card-subtitle { font-size: 0.9em; color: #999; }
        .success { color: #06A77D; }
        .warning { color: #F77F00; }
        .danger { color: #D62828; }
        .primary { color: #2E86AB; }
        .chart-container {
            background: white;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .grid-2 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
            gap: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f5f5f5;
            font-weight: 600;
            color: #333;
        }
        tr:hover { background: #f9f9f9; }
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
        }
        .badge-danger { background: #fee; color: #d62828; }
        .badge-warning { background: #fff4e6; color: #f77f00; }
        .badge-success { background: #e6f9f5; color: #06a77d; }
        .footer {
            text-align: center;
            color: white;
            padding: 20px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🇸🇴 Somalia Data Collection Quality Dashboard</h1>
            <p>Real-time monitoring and quality assurance for field data collection</p>
        </div>
"""
    
    def _create_summary_section(self, summary):
        """Create summary cards section"""
        quality_color = 'success' if summary['quality_score'] >= 85 else 'warning' if summary['quality_score'] >= 70 else 'danger'
        
        return f"""
        <div class="cards">
            <div class="card">
                <div class="card-title">Total Records</div>
                <div class="card-value primary">{summary['total_records']:,}</div>
                <div class="card-subtitle">Collected submissions</div>
            </div>
            <div class="card">
                <div class="card-title">Quality Score</div>
                <div class="card-value {quality_color}">{summary['quality_score']:.1f}%</div>
                <div class="card-subtitle">Overall data quality</div>
            </div>
            <div class="card">
                <div class="card-title">Duplicates</div>
                <div class="card-value warning">{summary['duplicates']}</div>
                <div class="card-subtitle">{(summary['duplicates']/summary['total_records']*100):.1f}% of records</div>
            </div>
            <div class="card">
                <div class="card-title">Duration Issues</div>
                <div class="card-value warning">{summary['duration_issues']}</div>
                <div class="card-subtitle">Outside 50-120 min range</div>
            </div>
            <div class="card">
                <div class="card-title">Incomplete</div>
                <div class="card-value danger">{summary['incomplete']}</div>
                <div class="card-subtitle">{(summary['incomplete']/summary['total_records']*100):.1f}% incomplete</div>
            </div>
        </div>
"""
    
    def _create_visualization_section(self):
        """Create visualizations section"""
        fig1 = self.plot_daily_trends()
        fig2 = self.plot_completion_by_district()
        fig3 = self.plot_duration_distribution()
        fig4 = self.plot_enumerator_performance()
        fig5 = self.plot_issues_breakdown()
        fig6 = self.plot_missing_values_heatmap()
        
        return f"""
        <div class="chart-container">
            <div id="daily-trends"></div>
        </div>
        
        <div class="grid-2">
            <div class="chart-container">
                <div id="completion-district"></div>
            </div>
            <div class="chart-container">
                <div id="duration-dist"></div>
            </div>
        </div>
        
        <div class="chart-container">
            <div id="enum-performance"></div>
        </div>
        
        <div class="grid-2">
            <div class="chart-container">
                <div id="issues-breakdown"></div>
            </div>
            <div class="chart-container">
                <div id="missing-heatmap"></div>
            </div>
        </div>
        
        <script>
            Plotly.newPlot('daily-trends', {fig1.to_json()});
            Plotly.newPlot('completion-district', {fig2.to_json()});
            Plotly.newPlot('duration-dist', {fig3.to_json()});
            Plotly.newPlot('enum-performance', {fig4.to_json()});
            Plotly.newPlot('issues-breakdown', {fig5.to_json()});
            Plotly.newPlot('missing-heatmap', {fig6.to_json()});
        </script>
"""
    
    def _create_detailed_tables_section(self):
        """Create detailed data tables"""
        html = '<div class="chart-container"><h2 style="margin-bottom: 20px;">Detailed Quality Reports</h2>'
        
        # Enumerators with missing values
        missing_data = self.quality_report.get('missing_values', {})
        if missing_data:
            html += '<h3>Enumerators with Missing Values</h3><table><thead><tr>'
            html += '<th>Enumerator</th><th>Total Missing</th><th>Records</th><th>Missing Rate</th><th>Affected Fields</th></tr></thead><tbody>'
            
            for enum, data in sorted(missing_data.items(), key=lambda x: x[1]['total_missing'], reverse=True)[:10]:
                fields = ', '.join(list(data['missing_by_field'].keys())[:3])
                if len(data['missing_by_field']) > 3:
                    fields += '...'
                html += f"<tr><td>{enum}</td><td><span class='badge badge-warning'>{data['total_missing']}</span></td>"
                html += f"<td>{data['records_count']}</td><td>{data['missing_rate']:.1f}%</td><td>{fields}</td></tr>"
            
            html += '</tbody></table><br>'
        
        # Incomplete submissions
        incomplete_data = self.quality_report.get('incomplete', {}).get('by_enumerator', pd.DataFrame())
        if not incomplete_data.empty:
            html += '<h3>Incomplete Submissions by Enumerator</h3><table><thead><tr>'
            html += '<th>Enumerator</th><th>Incomplete Count</th><th>Missing Fields</th></tr></thead><tbody>'
            
            for idx, row in incomplete_data.head(10).iterrows():
                html += f"<tr><td>{idx}</td><td><span class='badge badge-danger'>{row['incomplete_count']}</span></td>"
                html += f"<td>{row['missing_fields'][:100]}...</td></tr>"
            
            html += '</tbody></table><br>'
        
        # Duration issues
        duration_data = self.quality_report.get('duration_issues', {}).get('data', pd.DataFrame())
        if not duration_data.empty and 'enumerator_name' in duration_data.columns:
            html += '<h3>Duration Issues (Top 10)</h3><table><thead><tr>'
            html += '<th>Enumerator</th><th>District</th><th>Duration (min)</th><th>Issue</th></tr></thead><tbody>'
            
            for idx, row in duration_data.head(10).iterrows():
                issue = 'Too Short' if row['duration_minutes'] < 50 else 'Too Long'
                badge = 'badge-warning' if issue == 'Too Short' else 'badge-danger'
                html += f"<tr><td>{row.get('enumerator_name', 'N/A')}</td><td>{row.get('district', 'N/A')}</td>"
                html += f"<td>{row['duration_minutes']:.1f}</td><td><span class='badge {badge}'>{issue}</span></td></tr>"
            
            html += '</tbody></table>'
        
        html += '</div>'
        return html
    
    def _create_footer(self):
        """Create dashboard footer"""
        from datetime import datetime
        return f"""
        <div class="footer">
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Somalia Data Collection Quality Monitoring System</p>
        </div>
    </div>
</body>
</html>
"""
