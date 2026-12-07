
import tkinter as tk
from tkinter import ttk, messagebox, font
import requests
from PIL import Image, ImageTk, ImageFilter
import io
from datetime import datetime
import pytz

class DynamicWeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WeatherVision Pro")
        self.root.geometry("1200x800")
        
        # API Key (register at openweathermap.org)
        self.api_key = "3c24f49fe16c18dade2ad3a2d53b5aaf"  
        
        # Weather themes with reliable image URLs
        self.weather_themes = {
            "Clear": {
                "day": {
                    "bg_color": "#87CEEB",
                    "text_color": "#000000",
                    "icon": "☀️"
                },
                "night": {
                    "bg_color": "#0F0F2D",
                    "text_color": "#FFFFFF",
                    "icon": "🌕"
                }
            },
            "Clouds": {
                "day": {
                    "bg_color": "#B0C4DE",
                    "text_color": "#000000",
                    "icon": "⛅"
                },
                "night": {
                    "bg_color": "#303030",
                    "text_color": "#FFFFFF",
                    "icon": "☁️"
                }
            },
            "Rain": {
                "bg_color": "#4682B4",
                "text_color": "#FFFFFF",
                "icon": "🌧️"
            },
            "Thunderstorm": {
                "bg_color": "#00008B", 
                "text_color": "#FFFFFF",
                "icon": "⚡"
            },
            "Snow": {
                "bg_color": "#E6E6FA",
                "text_color": "#000000",
                "icon": "❄️"
            }
        }

        # Create UI
        self.setup_ui()
        
        # Set initial state
        self.update_clock()
        self.update_app_theme("default")

    def setup_ui(self):
        # Main background frame
        self.bg_frame = tk.Frame(self.root)
        self.bg_frame.pack(fill="both", expand=True)
        
        # Content frame (white background for content)
        self.content_frame = tk.Frame(self.bg_frame, bg="white", 
                                    bd=5, relief="groove", padx=20, pady=20)
        self.content_frame.place(relx=0.5, rely=0.5, anchor="center", 
                               width=1000, height=700)
        
        # Header
        self.header_frame = tk.Frame(self.content_frame, bg="white")
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        self.title_label = tk.Label(self.header_frame, text="WeatherVision Pro",
                                  font=("Helvetica", 24, "bold"), bg="white", fg="#2a5885")
        self.title_label.pack(side="left")
        
        self.datetime_label = tk.Label(self.header_frame, text="",
                                     font=("Arial", 12), bg="white", fg="#666666")
        self.datetime_label.pack(side="right")
        
        # Search area
        self.search_frame = tk.Frame(self.content_frame, bg="white")
        self.search_frame.pack(pady=10)
        
        self.location_entry = tk.Entry(self.search_frame, font=("Arial", 16),
                                     width=30, bd=2, relief="groove")
        self.location_entry.pack(side="left", padx=5)
        
        self.search_btn = tk.Button(self.search_frame, text="Search", 
                                  font=("Arial", 14), bg="#4a90e2", fg="white",
                                  command=self.get_weather)
        self.search_btn.pack(side="left", padx=5)
        
        # Weather display area
        self.weather_frame = tk.Frame(self.content_frame, bg="white")
        self.weather_frame.pack(fill="both", expand=True, pady=20)
        
        # Left side - Main weather info
        self.left_frame = tk.Frame(self.weather_frame, bg="white")
        self.left_frame.pack(side="left", fill="both", expand=True, padx=20)
        
        self.weather_icon = tk.Label(self.left_frame, text="🌤️", 
                                   font=("Arial", 80), bg="white")
        self.weather_icon.pack(pady=20)
        
        self.temp_label = tk.Label(self.left_frame, text="",
                                 font=("Helvetica", 48, "bold"), bg="white", fg="#2a5885")
        self.temp_label.pack()
        
        self.desc_label = tk.Label(self.left_frame, text="",
                                 font=("Arial", 18), bg="white", fg="#666666")
        self.desc_label.pack()
        
        # Right side - Detailed info
        self.right_frame = tk.Frame(self.weather_frame, bg="white")
        self.right_frame.pack(side="left", fill="both", expand=True, padx=20)
        
        details = ["Feels Like", "Humidity", "Wind", "Pressure", "Visibility", "Sunrise", "Sunset"]
        self.detail_labels = {}
        
        for i, detail in enumerate(details):
            frame = tk.Frame(self.right_frame, bg="white")
            frame.pack(fill="x", pady=5)
            
            name = tk.Label(frame, text=f"{detail}:", font=("Arial", 14),
                          bg="white", fg="#666666", width=12, anchor="w")
            name.pack(side="left")
            
            value = tk.Label(frame, text="", font=("Arial", 14),
                           bg="white", fg="#333333", width=15, anchor="w")
            value.pack(side="left")
            
            self.detail_labels[detail] = value
        
        # Forecast area
        self.forecast_frame = tk.Frame(self.content_frame, bg="white")
        self.forecast_frame.pack(fill="x", pady=(20, 0))
        
        forecast_title = tk.Label(self.forecast_frame, text="5-Day Forecast",
                                font=("Arial", 16, "bold"), bg="white", fg="#2a5885")
        forecast_title.pack(anchor="w")
        
        self.forecast_days = []
        for i in range(5):
            day_frame = tk.Frame(self.forecast_frame, bg="#f5f5f5", bd=1, relief="groove",
                                padx=15, pady=10)
            day_frame.pack(side="left", expand=True, fill="both", padx=5)
            
            day_label = tk.Label(day_frame, text="", font=("Arial", 12, "bold"),
                               bg="#f5f5f5", fg="#2a5885")
            day_label.pack()
            
            icon_label = tk.Label(day_frame, text="", font=("Arial", 30),
                                bg="#f5f5f5")
            icon_label.pack(pady=5)
            
            temp_label = tk.Label(day_frame, text="", font=("Arial", 14),
                                bg="#f5f5f5", fg="#333333")
            temp_label.pack()
            
            self.forecast_days.append({
                "frame": day_frame,
                "day": day_label,
                "icon": icon_label,
                "temp": temp_label
            })

    def update_clock(self):
        """Update the date and time display"""
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        current_date = now.strftime("%A, %B %d, %Y")
        self.datetime_label.config(text=f"{current_time} | {current_date}")
        self.root.after(1000, self.update_clock)

    def update_app_theme(self, weather_condition):
        """Update background color based on weather"""
        theme = self.weather_themes.get(weather_condition, {})
        
        # Get day/night variation
        current_hour = datetime.now().hour
        is_daytime = 6 <= current_hour < 18
        
        if "day" in theme and is_daytime:
            theme = theme["day"]
        elif "night" in theme and not is_daytime:
            theme = theme["night"]
        
        # Update background color
        bg_color = theme.get("bg_color", "#2a5885")
        self.bg_frame.config(bg=bg_color)
        
        # Update icon if available
        if "icon" in theme:
            self.weather_icon.config(text=theme["icon"])

    def get_weather(self):
        """Fetch and display weather data"""
        location = self.location_entry.get().strip()
        if not location:
            messagebox.showwarning("Warning", "Please enter a location")
            return
        
        try:
            # Current weather
            weather_url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={self.api_key}&units=metric"
            response = requests.get(weather_url, timeout=10)
            response.raise_for_status()
            weather_data = response.json()
            
            # Forecast
            forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={location}&appid={self.api_key}&units=metric"
            forecast_response = requests.get(forecast_url, timeout=10)
            forecast_response.raise_for_status()
            forecast_data = forecast_response.json()
            
            # Update display
            self.display_weather(weather_data)
            self.display_forecast(forecast_data)
            
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Error", f"Failed to get weather data: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    def display_weather(self, data):
        """Display current weather information"""
        # Extract data
        city = data.get("name", "Unknown")
        country = data.get("sys", {}).get("country", "")
        temp = data.get("main", {}).get("temp", 0)
        feels_like = data.get("main", {}).get("feels_like", 0)
        humidity = data.get("main", {}).get("humidity", 0)
        pressure = data.get("main", {}).get("pressure", 0)
        wind_speed = data.get("wind", {}).get("speed", 0)
        visibility = data.get("visibility", 0)
        weather = data.get("weather", [{}])[0].get("main", "Unknown")
        description = data.get("weather", [{}])[0].get("description", "").capitalize()
        
        sunrise = datetime.fromtimestamp(data.get("sys", {}).get("sunrise", 0)).strftime("%H:%M")
        sunset = datetime.fromtimestamp(data.get("sys", {}).get("sunset", 0)).strftime("%H:%M")
        
        # Update UI
        self.title_label.config(text=f"WeatherVision Pro - {city}, {country}")
        self.temp_label.config(text=f"{temp}°C")
        self.desc_label.config(text=description)
        
        # Update theme based on weather condition
        self.update_app_theme(weather)
        
        # Update details
        self.detail_labels["Feels Like"].config(text=f"{feels_like}°C")
        self.detail_labels["Humidity"].config(text=f"{humidity}%")
        self.detail_labels["Wind"].config(text=f"{wind_speed} m/s")
        self.detail_labels["Pressure"].config(text=f"{pressure} hPa")
        self.detail_labels["Visibility"].config(text=f"{visibility} m")
        self.detail_labels["Sunrise"].config(text=sunrise)
        self.detail_labels["Sunset"].config(text=sunset)

    def display_forecast(self, data):
        """Display 5-day forecast"""
        # Group forecasts by date
        forecasts = {}
        for forecast in data.get("list", []):
            date = datetime.fromtimestamp(forecast["dt"]).strftime("%Y-%m-%d")
            if date not in forecasts:
                forecasts[date] = forecast
        
        # Show first 5 days
        dates = sorted(forecasts.keys())[:5]
        
        for i, date in enumerate(dates):
            if i >= len(self.forecast_days):
                break
                
            forecast = forecasts[date]
            date_obj = datetime.fromtimestamp(forecast["dt"])
            
            day_name = date_obj.strftime("%a")
            date_str = date_obj.strftime("%b %d")
            temp = forecast["main"]["temp"]
            weather = forecast["weather"][0]["main"]
            
            # Get appropriate icon
            theme = self.weather_themes.get(weather, {})
            if "day" in theme and date_obj.hour >= 6 and date_obj.hour < 18:
                icon = theme["day"].get("icon", "☀️")
            else:
                icon = theme.get("icon", "☀️")
            
            # Update UI
            day_info = self.forecast_days[i]
            day_info["day"].config(text=f"{day_name}\n{date_str}")
            day_info["temp"].config(text=f"{temp}°C")
            day_info["icon"].config(text=icon)

if __name__ == "__main__":
    root = tk.Tk()
    app = DynamicWeatherApp(root)
    root.mainloop()
