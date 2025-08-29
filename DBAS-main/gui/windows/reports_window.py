"""
Reports Window for analytics and data visualization
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from datetime import datetime, timedelta
import json
import os

from ..themes import COLORS, FONTS

class ReportsWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = None
        self.data = self.load_analytics_data()
        self.create_window()
        self.create_charts()
        
    def create_window(self):
        """Create reports window"""
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("DBAS Analytics & Reports")
        self.window.geometry("1200x800")
        self.window.resizable(True, True)
        
        # Make window modal
        self.window.transient(self.parent)
        self.window.grab_set()
        
        # Configure grid
        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Main frame
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self.main_frame, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(1, weight=1)
        
        header_label = ctk.CTkLabel(
            header_frame,
            text="📊 Analytics & Reports",
            font=FONTS["header"]
        )
        header_label.grid(row=0, column=0, padx=20, pady=15)
        
        # Date range selector
        date_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        date_frame.grid(row=0, column=2, padx=20, pady=10)
        
        ctk.CTkLabel(
            date_frame,
            text="📅 Date Range:",
            font=FONTS["body"]
        ).grid(row=0, column=0, padx=5)
        
        self.date_range_var = tk.StringVar(value="Last 7 Days")
        date_combo = ctk.CTkComboBox(
            date_frame,
            values=["Last 24 Hours", "Last 7 Days", "Last 30 Days", "All Time"],
            variable=self.date_range_var,
            command=self.update_date_range
        )
        date_combo.grid(row=0, column=1, padx=5)
        
        # Create tabview for different report types
        self.tabview = ctk.CTkTabview(self.main_frame)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # Create tabs
        self.create_overview_tab()
        self.create_trends_tab()
        self.create_detailed_tab()
        
        # Bottom buttons
        self.create_bottom_buttons()
        
    def create_overview_tab(self):
        """Create overview statistics tab"""
        tab = self.tabview.add("Overview")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Summary cards
        summary_frame = ctk.CTkFrame(tab)
        summary_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=10)
        summary_frame.grid_columnconfigure(0, weight=1)
        summary_frame.grid_columnconfigure(1, weight=1)
        summary_frame.grid_columnconfigure(2, weight=1)
        summary_frame.grid_columnconfigure(3, weight=1)
        
        # Create summary cards
        self.create_summary_card(summary_frame, "🚨 Total Alerts", "156", COLORS["critical"], 0, 0)
        self.create_summary_card(summary_frame, "⚠️ Warnings", "124", COLORS["warning"], 0, 1)
        self.create_summary_card(summary_frame, "🔴 Critical", "32", COLORS["critical"], 0, 2)
        self.create_summary_card(summary_frame, "⏱️ Avg Session", "2h 15m", COLORS["info"], 0, 3)
        
        # Charts frame
        charts_frame = ctk.CTkFrame(tab)
        charts_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)
        charts_frame.grid_columnconfigure(0, weight=1)
        charts_frame.grid_columnconfigure(1, weight=1)
        charts_frame.grid_rowconfigure(0, weight=1)
        
        # Alert types pie chart
        self.create_pie_chart_frame(charts_frame, "Alert Types Distribution", 0, 0)
        
        # Hourly distribution bar chart
        self.create_bar_chart_frame(charts_frame, "Alerts by Hour", 0, 1)
        
    def create_trends_tab(self):
        """Create trends analysis tab"""
        tab = self.tabview.add("Trends")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        # Trends frame
        trends_frame = ctk.CTkFrame(tab)
        trends_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)
        trends_frame.grid_columnconfigure(0, weight=1)
        trends_frame.grid_rowconfigure(0, weight=1)
        
        # Time series chart
        self.create_line_chart_frame(trends_frame, "Alert Trends Over Time", 0, 0)
        
    def create_detailed_tab(self):
        """Create detailed data tab"""
        tab = self.tabview.add("Detailed Data")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Filters frame
        filters_frame = ctk.CTkFrame(tab, height=60)
        filters_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        filters_frame.grid_columnconfigure(2, weight=1)
        
        ctk.CTkLabel(
            filters_frame,
            text="🔍 Filter:",
            font=FONTS["body"]
        ).grid(row=0, column=0, padx=15, pady=15)
        
        self.filter_var = tk.StringVar(value="All Alerts")
        filter_combo = ctk.CTkComboBox(
            filters_frame,
            values=["All Alerts", "Eyes Closed", "Head Tilt", "Phone Usage", "Food/Drink"],
            variable=self.filter_var,
            command=self.update_detailed_data
        )
        filter_combo.grid(row=0, column=1, padx=10, pady=15)
        
        # Export button
        export_btn = ctk.CTkButton(
            filters_frame,
            text="📤 Export Data",
            width=120,
            command=self.export_detailed_data
        )
        export_btn.grid(row=0, column=3, padx=15, pady=15)
        
        # Data table frame
        table_frame = ctk.CTkFrame(tab)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)
        
        # Create scrollable text widget for data table
        self.data_text = ctk.CTkTextbox(table_frame)
        self.data_text.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        
        # Load initial data
        self.update_detailed_data()
        
    def create_summary_card(self, parent, title, value, color, row, col):
        """Create a summary statistics card"""
        card = ctk.CTkFrame(parent, height=80)
        card.grid(row=row, column=col, sticky="ew", padx=10, pady=10)
        card.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"]
        )
        title_label.grid(row=0, column=0, pady=(15, 5))
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=FONTS["status"],
            text_color=color
        )
        value_label.grid(row=1, column=0, pady=(0, 15))
        
    def create_pie_chart_frame(self, parent, title, row, col):
        """Create frame for pie chart"""
        chart_frame = ctk.CTkFrame(parent)
        chart_frame.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ctk.CTkLabel(
            chart_frame,
            text=title,
            font=FONTS["subheader"]
        ).grid(row=0, column=0, pady=(15, 5))
        
        # Chart placeholder
        chart_placeholder = ctk.CTkFrame(chart_frame, height=200)
        chart_placeholder.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 15))
        
        ctk.CTkLabel(
            chart_placeholder,
            text="📊 Pie Chart\n(Chart will be generated here)",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"]
        ).grid(row=0, column=0, padx=20, pady=20)
        
    def create_bar_chart_frame(self, parent, title, row, col):
        """Create frame for bar chart"""
        chart_frame = ctk.CTkFrame(parent)
        chart_frame.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ctk.CTkLabel(
            chart_frame,
            text=title,
            font=FONTS["subheader"]
        ).grid(row=0, column=0, pady=(15, 5))
        
        # Chart placeholder
        chart_placeholder = ctk.CTkFrame(chart_frame, height=200)
        chart_placeholder.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 15))
        
        ctk.CTkLabel(
            chart_placeholder,
            text="📊 Bar Chart\n(Chart will be generated here)",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"]
        ).grid(row=0, column=0, padx=20, pady=20)
        
    def create_line_chart_frame(self, parent, title, row, col):
        """Create frame for line chart"""
        chart_frame = ctk.CTkFrame(parent)
        chart_frame.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ctk.CTkLabel(
            chart_frame,
            text=title,
            font=FONTS["subheader"]
        ).grid(row=0, column=0, pady=(15, 5))
        
        # Chart placeholder
        chart_placeholder = ctk.CTkFrame(chart_frame, height=300)
        chart_placeholder.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 15))
        
        ctk.CTkLabel(
            chart_placeholder,
            text="📈 Line Chart\n(Trends will be displayed here)",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"]
        ).grid(row=0, column=0, padx=20, pady=20)
        
    def create_bottom_buttons(self):
        """Create bottom control buttons"""
        buttons_frame = ctk.CTkFrame(self.main_frame, height=60, fg_color="transparent")
        buttons_frame.grid(row=2, column=0, pady=20)
        
        # Generate report button
        generate_btn = ctk.CTkButton(
            buttons_frame,
            text="📄 Generate PDF Report",
            width=160,
            command=self.generate_pdf_report
        )
        generate_btn.grid(row=0, column=0, padx=10)
        
        # Export data button
        export_btn = ctk.CTkButton(
            buttons_frame,
            text="📊 Export Excel",
            width=120,
            command=self.export_excel_report
        )
        export_btn.grid(row=0, column=1, padx=10)
        
        # Refresh data button
        refresh_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Refresh Data",
            width=120,
            command=self.refresh_data
        )
        refresh_btn.grid(row=0, column=2, padx=10)
        
        # Close button
        close_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Close",
            width=100,
            command=self.close_window
        )
        close_btn.grid(row=0, column=3, padx=10)
        
    def load_analytics_data(self):
        """Load analytics data from file"""
        try:
            if os.path.exists("analytics_data.json"):
                with open("analytics_data.json", "r") as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading analytics data: {e}")
            
        # Return sample data if no file exists
        return self.generate_sample_data()
        
    def generate_sample_data(self):
        """Generate sample analytics data for demonstration"""
        sample_data = {
            "sessions": [],
            "alerts": [],
            "summary": {
                "total_alerts": 156,
                "warning_alerts": 124,
                "critical_alerts": 32,
                "avg_session_duration": 135,  # minutes
                "alert_types": {
                    "Eyes Closed": 45,
                    "Head Tilt": 38,
                    "Phone Usage": 42,
                    "Food/Drink": 31
                }
            }
        }
        
        # Generate sample alert data
        base_time = datetime.now() - timedelta(days=30)
        for i in range(156):
            alert_time = base_time + timedelta(
                days=i // 5,
                hours=(i * 3) % 24,
                minutes=(i * 17) % 60
            )
            
            alert_types = ["Eyes Closed", "Head Tilt", "Phone Usage", "Food/Drink"]
            alert_type = alert_types[i % len(alert_types)]
            
            sample_data["alerts"].append({
                "timestamp": alert_time.isoformat(),
                "type": alert_type,
                "severity": "WARNING" if i % 5 != 0 else "CRITICAL",
                "duration": (i % 10) + 1
            })
            
        return sample_data
        
    def create_charts(self):
        """Create and display charts"""
        # This would create actual matplotlib charts
        # For now, we're using placeholders
        pass
        
    def update_date_range(self, value):
        """Update data based on selected date range"""
        # Filter data based on date range
        self.create_charts()
        self.update_detailed_data()
        
    def update_detailed_data(self, value=None):
        """Update detailed data table"""
        # Clear existing data
        self.data_text.delete("1.0", "end")
        
        # Sample detailed data
        header = "Timestamp\t\tType\t\tSeverity\tDuration\n"
        header += "-" * 60 + "\n"
        self.data_text.insert("end", header)
        
        # Add sample data rows
        for i, alert in enumerate(self.data.get("alerts", [])[:20]):  # Show first 20
            timestamp = alert.get("timestamp", "")[:19].replace("T", " ")
            alert_type = alert.get("type", "Unknown")
            severity = alert.get("severity", "WARNING")
            duration = alert.get("duration", 0)
            
            row = f"{timestamp}\t{alert_type}\t{severity}\t{duration}s\n"
            self.data_text.insert("end", row)
            
    def export_detailed_data(self):
        """Export detailed data to CSV"""
        filename = filedialog.asksaveasfilename(
            title="Export Detailed Data",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                # Create CSV content
                csv_content = "Timestamp,Type,Severity,Duration\n"
                for alert in self.data.get("alerts", []):
                    timestamp = alert.get("timestamp", "")
                    alert_type = alert.get("type", "Unknown")
                    severity = alert.get("severity", "WARNING")
                    duration = alert.get("duration", 0)
                    
                    csv_content += f"{timestamp},{alert_type},{severity},{duration}\n"
                    
                # Write to file
                with open(filename, "w") as f:
                    f.write(csv_content)
                    
                messagebox.showinfo("Export", f"Data exported successfully to:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export data: {e}")
                
    def generate_pdf_report(self):
        """Generate PDF report"""
        messagebox.showinfo("PDF Report", "PDF report generation feature coming soon!")
        
    def export_excel_report(self):
        """Export Excel report"""
        messagebox.showinfo("Excel Export", "Excel export feature coming soon!")
        
    def refresh_data(self):
        """Refresh analytics data"""
        self.data = self.load_analytics_data()
        self.create_charts()
        self.update_detailed_data()
        messagebox.showinfo("Refresh", "Data refreshed successfully!")
        
    def close_window(self):
        """Close reports window"""
        self.window.destroy()
