# 旅游信息爬虫使用指南

## 概述

这套爬虫系统可以帮你自动获取旅游相关信息，包括：
- 📋 **签证政策** - 各国最新签证要求
- 🏛️ **景点信息** - 目的地景点、门票、开放时间
- 🌤️ **天气数据** - 实时天气和天气预报
- 💱 **汇率物价** - 实时汇率和当地消费水平

## 快速开始

### 1. 安装依赖

```bash
pip install requests beautifulsoup4
```

### 2. 运行所有爬虫

```bash
python scripts/run_scrapers.py
```

### 3. 运行特定爬虫

```bash
# 只爬取签证政策
python scripts/run_scrapers.py --type visa --countries 日本 韩国 泰国

# 只爬取景点信息
python scripts/run_scrapers.py --type attraction --cities 东京 巴黎

# 只爬取天气数据
python scripts/run_scrapers.py --type weather --cities 东京 北京 上海

# 只爬取汇率数据
python scripts/run_scrapers.py --type exchange_rate --countries 日本 泰国 新加坡
```

## 爬虫详细说明

### 签证政策爬虫 (VisaScraper)

**数据源**: 各国大使馆官网、外交部网站

**获取内容**:
- 签证类型（单次、多次）
- 停留期限
- 申请材料
- 办理时间
- 最新政策更新

**示例代码**:
```python
from src.travel_agent.scrapers import VisaScraper

scraper = VisaScraper()
result = scraper.scrape(['日本', '韩国', '泰国'])
```

### 景点信息爬虫 (AttractionScraper)

**数据源**: Wikipedia API, Wikivoyage

**获取内容**:
- 景点名称
- 景点描述
- 所在城市
- 开放时间
- 门票价格

**示例代码**:
```python
from src.travel_agent.scrapers import AttractionScraper

scraper = AttractionScraper()
result = scraper.scrape(['东京', '巴黎', '伦敦'])
```

### 天气数据爬虫 (WeatherScraper)

**数据源**: Open-Meteo API (免费，无需密钥)

**获取内容**:
- 当前温度、湿度
- 天气状况
- 风速
- 未来7天预报

**示例代码**:
```python
from src.travel_agent.scrapers import WeatherScraper

scraper = WeatherScraper()
weather = scraper.get_current_weather('东京')
forecast = scraper.get_weather_forecast('东京', days=7)
```

### 汇率物价爬虫 (ExchangeRateScraper)

**数据源**: Exchange Rate API, Numbeo

**获取内容**:
- 实时汇率
- 当地餐饮价格
- 交通费用
- 物价水平对比

**示例代码**:
```python
from src.travel_agent.scrapers import ExchangeRateScraper

scraper = ExchangeRateScraper()
rates = scraper.get_exchange_rate('CNY')
cost = scraper.get_cost_of_living('日本')
```

## 在代码中使用

```python
from src.travel_agent.scrapers.scraper_runner import ScraperRunner

# 创建爬虫运行器
runner = ScraperRunner(output_dir='data/scraped')

# 配置要爬取的内容
config = {
    'visa': {'countries': ['日本', '韩国']},
    'attraction': {'cities': ['东京', '大阪']},
    'weather': {'cities': ['东京', '北京']},
    'exchange_rate': {'countries': ['日本', '泰国']}
}

# 运行所有爬虫
results = runner.run_all(config)

# 或运行单个爬虫
visa_result = runner.run_single('visa', countries=['日本', '韩国'])
```

## 输出格式

所有数据以JSON格式保存在 `data/scraped/` 目录:

- `visa_policies.json` - 签证政策
- `attractions.json` - 景点信息
- `weather.json` - 天气数据
- `exchange_rates.json` - 汇率数据

## 注意事项

1. **请求频率**: 爬虫已内置延迟机制，避免对目标网站造成压力
2. **数据源**: 部分数据源可能需要根据实际情况调整URL和解析逻辑
3. **API限制**: 免费API可能有请求频率限制，请合理使用
4. **法律合规**: 仅用于学习和研究，遵守robots.txt和相关法律法规

## 扩展爬虫

如需添加新的数据源，继承 `BaseScraper` 类:

```python
from src.travel_agent.scrapers.base_scraper import BaseScraper

class MyScraper(BaseScraper):
    def scrape(self, **kwargs):
        # 实现爬取逻辑
        return {'data': '...'}
```

## 故障排除

### 问题: 请求超时
**解决**: 增加延迟时间 `BaseScraper(delay_range=(3, 5))`

### 问题: 解析失败
**解决**: 检查网站HTML结构是否变化，更新选择器

### 问题: API限制
**解决**: 使用代理或降低请求频率

## 更新日志

- 2025-03-11: 初始版本，支持4种数据类型爬取
