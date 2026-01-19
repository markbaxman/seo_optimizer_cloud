"""Report generation for the WordPress AdSense Agent"""

from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
import json

class ReportGenerator:
    """Generates HTML reports for agent activities"""

    def __init__(self, reports_dir: Path):
        self.reports_dir = reports_dir
        self.reports_dir.mkdir(exist_ok=True)

    def generate_audit_report(self, audit_data: Dict[str, Any]) -> str:
        """Generate HTML report for Phase 1 audit"""

        timestamp = audit_data.get('timestamp', datetime.now().isoformat())
        site_url = audit_data.get('site_url', '')
        score = audit_data.get('adsense_readiness_score', 0)
        posts = audit_data.get('posts_analysis', {})
        pages = audit_data.get('pages_analysis', {})
        issues = audit_data.get('issues', [])
        recommendations = audit_data.get('recommendations', [])

        # Determine score color
        if score >= 80:
            score_color = '#28a745'
            score_label = 'Excellent'
        elif score >= 60:
            score_color = '#ffc107'
            score_label = 'Good'
        elif score >= 40:
            score_color = '#fd7e14'
            score_label = 'Needs Improvement'
        else:
            score_color = '#dc3545'
            score_label = 'Poor'

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AdSense Readiness Audit Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; background: #f5f5f5; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #2c3e50; margin-bottom: 10px; font-size: 2.5em; }}
        h2 {{ color: #34495e; margin-top: 30px; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 2px solid #3498db; }}
        h3 {{ color: #555; margin-top: 20px; margin-bottom: 10px; }}
        .header {{ text-align: center; margin-bottom: 40px; }}
        .timestamp {{ color: #7f8c8d; font-size: 0.9em; }}
        .score-box {{ text-align: center; margin: 40px auto; padding: 30px; background: linear-gradient(135deg, {score_color} 0%, {score_color}dd 100%); color: white; border-radius: 10px; max-width: 400px; }}
        .score-number {{ font-size: 4em; font-weight: bold; }}
        .score-label {{ font-size: 1.5em; margin-top: 10px; }}
        .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin: 30px 0; }}
        .metric-card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #3498db; }}
        .metric-label {{ color: #7f8c8d; font-size: 0.9em; text-transform: uppercase; margin-bottom: 5px; }}
        .metric-value {{ font-size: 2em; font-weight: bold; color: #2c3e50; }}
        .issue {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 10px 0; border-radius: 4px; }}
        .issue.critical {{ background: #f8d7da; border-left-color: #dc3545; }}
        .issue.medium {{ background: #fff3cd; border-left-color: #ffc107; }}
        .severity {{ display: inline-block; padding: 3px 8px; border-radius: 3px; font-size: 0.8em; font-weight: bold; text-transform: uppercase; margin-right: 10px; }}
        .severity.critical {{ background: #dc3545; color: white; }}
        .severity.medium {{ background: #ffc107; color: #333; }}
        .recommendation {{ background: #d1ecf1; border-left: 4px solid #17a2b8; padding: 15px; margin: 10px 0; border-radius: 4px; }}
        .post-list {{ background: #f8f9fa; padding: 15px; border-radius: 4px; margin: 10px 0; }}
        .post-item {{ padding: 8px 0; border-bottom: 1px solid #dee2e6; }}
        .post-item:last-child {{ border-bottom: none; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #dee2e6; }}
        th {{ background: #f8f9fa; font-weight: 600; }}
        .badge {{ display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 0.85em; font-weight: 500; }}
        .badge-success {{ background: #d4edda; color: #155724; }}
        .badge-warning {{ background: #fff3cd; color: #856404; }}
        .badge-danger {{ background: #f8d7da; color: #721c24; }}
        .footer {{ margin-top: 50px; padding-top: 20px; border-top: 2px solid #dee2e6; text-align: center; color: #7f8c8d; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 AdSense Readiness Audit Report</h1>
            <p class="timestamp">Generated: {datetime.fromisoformat(timestamp).strftime('%B %d, %Y at %I:%M %p')}</p>
            <p><strong>Site:</strong> {site_url}</p>
        </div>

        <div class="score-box">
            <div class="score-number">{score:.0f}</div>
            <div class="score-label">{score_label}</div>
            <p style="margin-top: 15px; font-size: 0.9em;">AdSense Readiness Score</p>
        </div>

        <h2>📊 Content Overview</h2>
        <div class="metric-grid">
            <div class="metric-card">
                <div class="metric-label">Total Posts</div>
                <div class="metric-value">{posts.get('total_posts', 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Healthy Posts</div>
                <div class="metric-value">{len(posts.get('healthy_posts', []))}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Posts Need Work</div>
                <div class="metric-value">{len(posts.get('posts_under_min_length', []))}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Average Word Count</div>
                <div class="metric-value">{posts.get('average_word_count', 0)}</div>
            </div>
        </div>

        <h2>🚨 Critical Issues ({len([i for i in issues if i.get('severity') == 'critical'])})</h2>
"""

        # Critical issues
        critical_issues = [i for i in issues if i.get('severity') == 'critical']
        if critical_issues:
            for issue in critical_issues:
                affected_count = len(issue.get('affected_posts', []))
                html += f"""
        <div class="issue critical">
            <span class="severity critical">{issue.get('severity', 'unknown')}</span>
            <strong>{issue.get('category', 'General').replace('_', ' ').title()}:</strong> {issue.get('message', '')}
"""
                if affected_count > 0:
                    html += f"            <span class=\"badge badge-danger\">{affected_count} posts affected</span>\n"
                html += "        </div>\n"
        else:
            html += "        <p>✅ No critical issues found!</p>\n"

        html += f"""
        <h2>⚠️ Medium Priority Issues ({len([i for i in issues if i.get('severity') == 'medium'])})</h2>
"""

        # Medium issues
        medium_issues = [i for i in issues if i.get('severity') == 'medium']
        if medium_issues:
            for issue in medium_issues:
                affected_count = len(issue.get('affected_posts', []))
                html += f"""
        <div class="issue medium">
            <span class="severity medium">{issue.get('severity', 'unknown')}</span>
            <strong>{issue.get('category', 'General').replace('_', ' ').title()}:</strong> {issue.get('message', '')}
"""
                if affected_count > 0:
                    html += f"            <span class=\"badge badge-warning\">{affected_count} posts affected</span>\n"
                html += "        </div>\n"
        else:
            html += "        <p>✅ No medium priority issues found!</p>\n"

        # Missing pages
        missing_pages = pages.get('missing_required_pages', [])
        if missing_pages:
            html += f"""
        <h2>📄 Missing Required Pages ({len(missing_pages)})</h2>
        <div class="post-list">
"""
            for page in missing_pages:
                html += f"            <div class=\"post-item\">❌ {page}</div>\n"
            html += "        </div>\n"

        # Posts needing improvement
        posts_under_length = posts.get('posts_under_min_length', [])
        if posts_under_length:
            html += f"""
        <h2>📝 Posts Under Minimum Length ({len(posts_under_length)})</h2>
        <table>
            <thead>
                <tr>
                    <th>Post Title</th>
                    <th>Word Count</th>
                    <th>Action Required</th>
                </tr>
            </thead>
            <tbody>
"""
            for post in posts_under_length[:20]:
                word_count = post.get('word_count', 0)
                html += f"""
                <tr>
                    <td>{post.get('title', 'Untitled')}</td>
                    <td><span class="badge badge-danger">{word_count} words</span></td>
                    <td>Expand to 1500+ words</td>
                </tr>
"""
            html += """
            </tbody>
        </table>
"""

        # Recommendations
        if recommendations:
            html += """
        <h2>💡 Recommendations</h2>
"""
            for rec in recommendations:
                html += f"""
        <div class="recommendation">
            <strong>{rec.get('category', 'General').replace('_', ' ').title()}:</strong> {rec.get('message', '')}
        </div>
"""

        # Readability scores
        if posts.get('average_readability'):
            html += """
        <h2>📖 Average Readability Scores</h2>
        <div class="metric-grid">
"""
            readability = posts['average_readability']
            html += f"""
            <div class="metric-card">
                <div class="metric-label">Flesch Reading Ease</div>
                <div class="metric-value">{readability.get('flesch_reading_ease', 0):.1f}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Grade Level</div>
                <div class="metric-value">{readability.get('flesch_kincaid_grade', 0):.1f}</div>
            </div>
"""
            html += "        </div>\n"

        html += """
        <div class="footer">
            <p>Generated by WordPress AdSense Optimization Agent</p>
            <p>This report analyzes your site's readiness for Google AdSense approval</p>
        </div>
    </div>
</body>
</html>
"""

        # Save report
        filename = f"audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        report_path = self.reports_dir / filename

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return str(report_path)

    def generate_activity_report(self, activity_data: Dict[str, Any]) -> str:
        """Generate report for agent activities"""

        timestamp = activity_data.get('timestamp', datetime.now().isoformat())
        phase = activity_data.get('phase', 'Unknown')
        actions = activity_data.get('actions', [])
        created_posts = activity_data.get('created_posts', [])
        updated_posts = activity_data.get('updated_posts', [])
        created_pages = activity_data.get('created_pages', [])
        errors = activity_data.get('errors', [])

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agent Activity Report - {phase}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; background: #f5f5f5; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #2c3e50; margin-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 2px solid #3498db; }}
        .header {{ text-align: center; margin-bottom: 40px; }}
        .timestamp {{ color: #7f8c8d; font-size: 0.9em; }}
        .summary-box {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin: 30px 0; }}
        .summary-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 20px; }}
        .summary-item {{ text-align: center; }}
        .summary-number {{ font-size: 2.5em; font-weight: bold; }}
        .summary-label {{ font-size: 0.9em; opacity: 0.9; }}
        .action-item {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 4px; border-left: 4px solid #28a745; }}
        .post-card {{ background: #ffffff; border: 1px solid #dee2e6; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .post-title {{ font-size: 1.2em; font-weight: 600; color: #2c3e50; margin-bottom: 10px; }}
        .post-meta {{ color: #7f8c8d; font-size: 0.9em; }}
        .error-item {{ background: #f8d7da; border-left: 4px solid #dc3545; padding: 15px; margin: 10px 0; border-radius: 4px; }}
        .badge {{ display: inline-block; padding: 4px 12px; border-radius: 4px; font-size: 0.85em; font-weight: 500; margin: 2px; }}
        .badge-success {{ background: #d4edda; color: #155724; }}
        .badge-info {{ background: #d1ecf1; color: #0c5460; }}
        .badge-primary {{ background: #cce5ff; color: #004085; }}
        .footer {{ margin-top: 50px; padding-top: 20px; border-top: 2px solid #dee2e6; text-align: center; color: #7f8c8d; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Agent Activity Report</h1>
            <h2 style="border: none; color: #7f8c8d;">{phase}</h2>
            <p class="timestamp">Generated: {datetime.fromisoformat(timestamp).strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>

        <div class="summary-box">
            <h3 style="color: white; border: none;">Activity Summary</h3>
            <div class="summary-grid">
                <div class="summary-item">
                    <div class="summary-number">{len(created_posts)}</div>
                    <div class="summary-label">Posts Created</div>
                </div>
                <div class="summary-item">
                    <div class="summary-number">{len(updated_posts)}</div>
                    <div class="summary-label">Posts Updated</div>
                </div>
                <div class="summary-item">
                    <div class="summary-number">{len(created_pages)}</div>
                    <div class="summary-label">Pages Created</div>
                </div>
                <div class="summary-item">
                    <div class="summary-number">{len(errors)}</div>
                    <div class="summary-label">Errors</div>
                </div>
            </div>
        </div>
"""

        # Actions taken
        if actions:
            html += """
        <h2>✅ Actions Taken</h2>
"""
            for action in actions:
                html += f"""
        <div class="action-item">
            ✓ {action}
        </div>
"""

        # Created posts
        if created_posts:
            html += f"""
        <h2>📝 New Posts Created ({len(created_posts)})</h2>
"""
            for post in created_posts:
                html += f"""
        <div class="post-card">
            <div class="post-title">{post.get('title', 'Untitled')}</div>
            <div class="post-meta">
                <span class="badge badge-success">Published</span>
                <span class="badge badge-info">{post.get('word_count', 0)} words</span>
"""
                if post.get('url'):
                    html += f"                <a href=\"{post['url']}\" target=\"_blank\" class=\"badge badge-primary\">View Post</a>\n"
                html += "            </div>\n        </div>\n"

        # Updated posts
        if updated_posts:
            html += f"""
        <h2>🔄 Posts Updated ({len(updated_posts)})</h2>
"""
            for post in updated_posts:
                html += f"""
        <div class="post-card">
            <div class="post-title">{post.get('title', 'Untitled')}</div>
            <div class="post-meta">
                <span class="badge badge-info">Updated</span>
"""
                if post.get('improvements'):
                    html += f"                <span class=\"badge badge-success\">{len(post['improvements'])} improvements</span>\n"
                html += "            </div>\n        </div>\n"

        # Created pages
        if created_pages:
            html += f"""
        <h2>📄 Pages Created ({len(created_pages)})</h2>
"""
            for page in created_pages:
                html += f"""
        <div class="post-card">
            <div class="post-title">{page.get('title', 'Untitled')}</div>
            <div class="post-meta">
                <span class="badge badge-success">Published</span>
"""
                if page.get('url'):
                    html += f"                <a href=\"{page['url']}\" target=\"_blank\" class=\"badge badge-primary\">View Page</a>\n"
                html += "            </div>\n        </div>\n"

        # Errors
        if errors:
            html += f"""
        <h2>❌ Errors Encountered ({len(errors)})</h2>
"""
            for error in errors:
                html += f"""
        <div class="error-item">
            <strong>Error:</strong> {error.get('message', 'Unknown error')}
"""
                if error.get('context'):
                    html += f"            <br><small>Context: {error['context']}</small>\n"
                html += "        </div>\n"

        html += """
        <div class="footer">
            <p>Generated by WordPress AdSense Optimization Agent</p>
        </div>
    </div>
</body>
</html>
"""

        # Save report
        filename = f"activity_report_{phase.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        report_path = self.reports_dir / filename

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html)

        return str(report_path)

    def save_json_report(self, data: Dict[str, Any], filename: str) -> str:
        """Save report data as JSON"""
        json_path = self.reports_dir / f"{filename}.json"

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        return str(json_path)
