# Weather API - 天气查询工具

> 🌤️ 获取实时天气和预报，支持多种数据源

## 功能

- ✅ 实时天气查询
- ✅ 7天天气预报
- ✅ 空气质量指数 (AQI)
- ✅ 气象预警
- ✅ 多城市查询
- ✅ 精美 CLI 输出

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
# 查询上海天气
python weather.py Shanghai

# 查询北京天气（带详细输出）
python weather.py Beijing --detail

# 查询天气并保存
python weather.py Tokyo --save

# 空气质量
python weather.py "New York" --aqi
```

## 配置

使用 Open-Meteo（免费无需 API Key）或天气API。

## 技术栈

- Python 3.8+
- requests - HTTP 请求
- rich - 彩色输出

---

*由小玄特助维护*