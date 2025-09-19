"""
Report generation utilities for Smart Trading AI Assistant
"""

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import matplotlib.pyplot as plt
import io
import base64
import logging
from datetime import datetime
from typing import Dict, List, Optional
import os

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generate PDF reports with portfolio analysis and market insights"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.styles = getSampleStyleSheet()
        self.report_dir = "reports"
        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)
    
    def generate_portfolio_report(self, portfolio_data: List[Dict], 
                                market_data: Dict, 
                                predictions: List[Dict],
                                sentiment_data: Dict,
                                filename: Optional[str] = None) -> str:
        """Generate a comprehensive portfolio report"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"portfolio_report_{timestamp}.pdf"
            
            filepath = os.path.join(self.report_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
            )
            story.append(Paragraph("Smart Trading AI Assistant", title_style))
            story.append(Paragraph("Portfolio Analysis Report", self.styles['Heading2']))
            story.append(Spacer(1, 12))
            
            # Report date
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                                 self.styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Portfolio Summary
            story.append(Paragraph("Portfolio Summary", self.styles['Heading3']))
            
            # Calculate portfolio metrics
            total_value = sum(holding['quantity'] * holding['current_price'] 
                            for holding in portfolio_data)
            total_cost = sum(holding['quantity'] * holding['buy_price'] 
                           for holding in portfolio_data)
            total_pl = total_value - total_cost
            total_pl_pct = (total_pl / total_cost * 100) if total_cost > 0 else 0
            
            summary_data = [
                ['Metric', 'Value'],
                ['Total Portfolio Value', f"${total_value:,.2f}"],
                ['Total Cost Basis', f"${total_cost:,.2f}"],
                ['Total P/L', f"${total_pl:,.2f}"],
                ['Total P/L %', f"{total_pl_pct:.2f}%"]
            ]
            
            summary_table = Table(summary_data)
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Holdings Table
            story.append(Paragraph("Current Holdings", self.styles['Heading3']))
            
            if portfolio_data:
                holdings_data = [['Symbol', 'Quantity', 'Buy Price', 'Current Price', 'P/L', 'P/L %']]
                for holding in portfolio_data:
                    pl = holding['quantity'] * (holding['current_price'] - holding['buy_price'])
                    pl_pct = ((holding['current_price'] / holding['buy_price']) - 1) * 100
                    holdings_data.append([
                        holding['symbol'],
                        f"{holding['quantity']:.2f}",
                        f"${holding['buy_price']:.2f}",
                        f"${holding['current_price']:.2f}",
                        f"${pl:.2f}",
                        f"{pl_pct:.2f}%"
                    ])
                
                holdings_table = Table(holdings_data)
                holdings_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(holdings_table)
            
            story.append(Spacer(1, 20))
            
            # Market Insights
            story.append(Paragraph("Market Insights", self.styles['Heading3']))
            
            # Add sentiment analysis
            if sentiment_data:
                story.append(Paragraph(f"Overall Market Sentiment: {sentiment_data.get('score', 0):.2f}", 
                                     self.styles['Normal']))
                story.append(Spacer(1, 12))
            
            # Add predictions summary
            if predictions:
                story.append(Paragraph("Price Predictions Summary:", self.styles['Normal']))
                for pred in predictions[:5]:  # Show top 5 predictions
                    story.append(Paragraph(
                        f"• {pred['symbol']}: ${pred['predicted_price']:.2f} "
                        f"(Confidence: {pred['confidence']:.0%})", 
                        self.styles['Normal']
                    ))
            
            story.append(Spacer(1, 20))
            
            # Disclaimer
            story.append(Paragraph("Disclaimer", self.styles['Heading3']))
            story.append(Paragraph(
                "This report is for educational purposes only and does not constitute financial advice. "
                "Predictions are based on historical data/models and carry inherent risks.",
                self.styles['Normal']
            ))
            
            # Build PDF
            doc.build(story)
            logger.info(f"Portfolio report generated: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generating portfolio report: {e}")
            return ""
    
    def generate_performance_chart(self, portfolio_data: List[Dict]) -> Optional[str]:
        """Generate a performance chart for the portfolio"""
        try:
            if not portfolio_data:
                return None
            
            # Create a simple bar chart of holdings performance
            symbols = [h['symbol'] for h in portfolio_data]
            pl_percentages = [
                ((h['current_price'] / h['buy_price']) - 1) * 100 
                for h in portfolio_data
            ]
            
            plt.figure(figsize=(10, 6))
            bars = plt.bar(symbols, pl_percentages, color=['green' if x >= 0 else 'red' for x in pl_percentages])
            plt.title('Portfolio Performance by Holding')
            plt.ylabel('P/L Percentage (%)')
            plt.xticks(rotation=45)
            
            # Add value labels on bars
            for bar, value in zip(bars, pl_percentages):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + (0.5 if value >= 0 else -1),
                        f'{value:.1f}%', ha='center', va='bottom' if value >= 0 else 'top')
            
            plt.tight_layout()
            
            # Save to bytes
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png')
            img_buffer.seek(0)
            plt.close()
            
            # Convert to base64 for embedding
            img_str = base64.b64encode(img_buffer.getvalue()).decode()
            return img_str
            
        except Exception as e:
            logger.error(f"Error generating performance chart: {e}")
            return None

if __name__ == "__main__":
    # Example usage
    config = {}  # In a real implementation, this would come from config.yaml
    
    generator = ReportGenerator(config)
    
    # Sample data
    portfolio_data = [
        {
            'symbol': 'AAPL',
            'quantity': 10,
            'buy_price': 150.00,
            'current_price': 175.50
        },
        {
            'symbol': 'TSLA',
            'quantity': 5,
            'buy_price': 200.00,
            'current_price': 250.30
        }
    ]
    
    market_data = {}
    predictions = [
        {
            'symbol': 'AAPL',
            'predicted_price': 180.25,
            'confidence': 0.85
        }
    ]
    sentiment_data = {'score': 0.45}
    
    # Generate report
    report_path = generator.generate_portfolio_report(
        portfolio_data, 
        market_data, 
        predictions, 
        sentiment_data
    )
    
    if report_path:
        print(f"Report generated successfully: {report_path}")
    else:
        print("Failed to generate report")