---
name: binance-data
description: 获取 Binance 公共市场历史数据。使用此技能下载现货 (spot) 和合约 (futures) 的 K 线 (klines)、聚合交易 (aggTrades)、原始交易 (trades) 数据。支持按日期范围、交易对、时间间隔精确下载。
---

# Binance Data 技能

## 核心功能

从 https://data.binance.vision/ 下载 Binance 历史市场数据：

- **现货数据 (spot)**: `/data/spot/`
- **USD-M 合约 (um)**: `/data/futures/um/`
- **COIN-M 合约 (cm)**: `/data/futures/cm/`

支持的数据类型：`klines`、`aggTrades`、`trades`

## 快速使用

### 1. 下载数据

```bash
# 使用工具脚本下载 K 线数据
python3 scripts/download.py -t spot -d klines -s BTCUSDT -i 1h -y 2024 -m 1

# 下载聚合交易数据 (aggTrades 不需要 interval)
python3 scripts/download.py -t spot -d aggTrades -s BTCUSDT --daily --start-date 2024-01-01 --end-date 2024-01-07

# 或直接使用 curl
curl -O "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"
curl -O "https://data.binance.vision/data/spot/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2024-01-01.zip"
```

### 2. 查看可用交易对

```bash
python3 scripts/download.py -t spot -d klines --list-symbols
```

## 数据格式

### URL 结构

**K 线数据 (klines)** - 包含 interval 子目录:

月度数据:
```
https://data.binance.vision/data/{trading_type}/monthly/klines/{SYMBOL}/{interval}/{SYMBOL}-{interval}-{YEAR}-{MONTH}.zip
```

每日数据:
```
https://data.binance.vision/data/{trading_type}/daily/klines/{SYMBOL}/{interval}/{SYMBOL}-{interval}-{DATE}.zip
```

**聚合交易 (aggTrades) 和原始交易 (trades)** - 不含 interval 子目录:

月度数据:
```
https://data.binance.vision/data/{trading_type}/monthly/{data_type}/{SYMBOL}/{SYMBOL}-{data_type}-{YEAR}-{MONTH}.zip
```

每日数据:
```
https://data.binance.vision/data/{trading_type}/daily/{data_type}/{SYMBOL}/{SYMBOL}-{data_type}-{DATE}.zip
```

### K 线数据列

| 列 | 说明 |
|---|---|
| Open time | 开盘时间 |
| Open | 开盘价 |
| High | 最高价 |
| Low | 最低价 |
| Close | 收盘价 |
| Volume | 成交量 |
| Close time | 收盘时间 |
| Quote asset volume | 成交额 |
| Number of trades | 交易笔数 |
| Taker buy base asset volume | 主动买入成交量 |
| Taker buy quote asset volume | 主动买入成交额 |
| Ignore | 忽略 |

支持的 K 线间隔：`1s`, `1m`, `3m`, `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `6h`, `8h`, `12h`, `1d`, `3d`, `1w`, `1mo`

## 注意事项

1. **时间戳**: 2025-01-01 起现货数据时间戳单位为微秒 (之前为毫秒)
2. **数据更新**: 每日数据次日更新，月度数据每月第一个周一更新
3. **校验和**: 每个 zip 文件有对应的 `.CHECKSUM` 文件

## 相关资源

- 详细 API 文档：见 `references/api.md`
- 使用示例：见 `references/examples.md`
