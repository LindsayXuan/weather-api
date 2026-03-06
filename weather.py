#!/usr/bin/env python3
"""
Weather API - 天气查询工具

使用 Open-Meteo API (免费无需 API Key)
"""

import argparse
import json
import sys
import urllib.request
import urllib.parse
from datetime import datetime
from typing import Optional

try:
    from rich.console import Console
    from rich.table import Table
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# 城市坐标缓存
CITY_COORDS = {
    "shanghai": {"lat": 31.2304, "lon": 121.4737},
    "beijing": {"lat": 39.9042, "lon": 116.4074},
    "tokyo": {"lat": 35.6762, "lon": 139.6503},
    "new york": {"lat": 40.7128, "lon": -74.0060},
    "london": {"lat": 51.5074, "lon": -0.1278},
    "paris": {"lat": 48.8566, "lon": 2.3522},
    "sydney": {"lat": -33.8688, "lon": 151.2093},
    "hong kong": {"lat": 22.3193, "lon": 114.1694},
    "singapore": {"lat": 1.3521, "lon": 103.8198},
    "seoul": {"lat": 37.5665, "lon": 126.9780},
    "los angeles": {"lat": 34.0522, "lon": -118.2437},
    "dubai": {"lat": 25.2048, "lon": 55.2708},
}

console = Console()

def get_weather_data(lat: float, lon: float) -> Optional[dict]:
    """获取天气数据"""
    url = f"https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,weather_code,cloud_cover,wind_speed_10m,wind_direction_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
        "timezone": "auto",
        "forecast_days": 7
    }
    
    url += "?" + urllib.parse.urlencode(params)
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"❌ 获取天气数据失败: {e}")
        return None

def get_weather_code_desc(code: int) -> str:
    """天气代码描述"""
    codes = {
        0: "☀️ 晴",
        1: "🌤️ 晴间多云",
        2: "⛅ 多云",
        3: "☁️ 阴",
        45: "🌫️ 雾",
        48: "🌫️ 雾凇",
        51: "🌧️ 小雨",
        53: "🌧️ 中雨",
        55: "🌧️ 大雨",
        61: "🌧️ 雨",
        63: "🌧️ 中雨",
        65: "🌧️ 大雨",
        71: "❄️ 小雪",
        73: "❄️ 中雪",
        75: "❄️ 大雪",
        77: "🌨️ 雪粒",
        80: "🌦️ 阵雨",
        81: "🌦️ 阵雨",
        82: "🌦️ 强阵雨",
        85: "🌨️ 阵雪",
        86: "🌨️ 大阵雪",
        95: "⛈️ 雷暴",
        96: "⛈️ 雷暴+冰雹",
        99: "⛈️ 强雷暴",
    }
    return codes.get(code, "🌡️ 未知")

def format_output(data: dict, city: str, detail: bool = False):
    """格式化输出"""
    current = data.get("current", {})
    daily = data.get("daily", {})
    
    if RICH_AVAILABLE:
        # 简洁标题
        console.print(f"\n🌤️  {city} 天气", style="bold cyan")
        console.print(f"   更新时间: {datetime.now().strftime('%H:%M')}\n")
        
        # 当前天气
        temp = current.get("temperature_2m", "N/A")
        humidity = current.get("relative_humidity_2m", "N/A")
        wind = current.get("wind_speed_10m", "N/A")
        code = current.get("weather_code", 0)
        
        console.print(f"   🌡️ 温度: {temp}°C")
        console.print(f"   💧 湿度: {humidity}%")
        console.print(f"   🌬️ 风速: {wind} km/h")
        console.print(f"   ☁️ 天气: {get_weather_code_desc(code)}")
        
        # 7天预报
        if daily.get("time"):
            table = Table(title="\n📅 7天预报", box=None)
            table.add_column("日期", style="cyan")
            table.add_column("天气", style="white")
            table.add_column("高温", justify="right")
            table.add_column("低温", justify="right")
            table.add_column("降水", justify="right")
            
            for i in range(min(7, len(daily["time"]))):
                date = daily["time"][i][-5:]  # MM-DD
                code = daily["weather_code"][i]
                temp_max = daily["temperature_2m_max"][i]
                temp_min = daily["temperature_2m_min"][i]
                precip = daily["precipitation_probability_max"][i]
                
                table.add_row(
                    date,
                    get_weather_code_desc(code),
                    f"{temp_max}°",
                    f"{temp_min}°",
                    f"💧{precip}%"
                )
            
            console.print(table)
    else:
        # 简单输出
        print(f"\n=== {city} 天气 ===")
        print(f"温度: {current.get('temperature_2m')}°C")
        print(f"湿度: {current.get('relative_humidity_2m')}%")
        print(f"风速: {current.get('wind_speed_10m')} km/h")
        print(f"天气: {get_weather_code_desc(current.get('weather_code', 0))}")

def main():
    parser = argparse.ArgumentParser(description="🌤️ 天气查询工具")
    parser.add_argument("city", nargs="?", help="城市名称")
    parser.add_argument("--detail", "-d", action="store_true", help="详细输出")
    parser.add_argument("--aqi", "-a", action="store_true", help="显示空气质量")
    parser.add_argument("--save", "-s", action="store_true", help="保存到文件")
    args = parser.parse_args()
    
    city = args.city or "Shanghai"
    city_lower = city.lower()
    
    # 查找城市坐标
    coords = CITY_COORDS.get(city_lower)
    if not coords:
        console.print(f"❌ 未找到城市: {city}")
        console.print(f"支持的城市: {', '.join(CITY_COORDS.keys())}")
        sys.exit(1)
    
    # 获取天气
    data = get_weather_data(coords["lat"], coords["lon"])
    if not data:
        sys.exit(1)
    
    # 输出
    format_output(data, city, args.detail)
    
    # 保存
    if args.save:
        filename = f"weather_{city_lower.replace(' ', '_')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        console.print(f"\n💾 已保存到: {filename}")

if __name__ == "__main__":
    main()