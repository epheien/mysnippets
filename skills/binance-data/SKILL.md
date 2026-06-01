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

支持的数据类型：
- `klines` — K 线（支持 interval 参数）
- `aggTrades` — 聚合交易
- `trades` — 原始交易
- `indexPriceKlines` — 指数价格 K 线（仅合约）
- `markPriceKlines` — 标记价格 K 线（仅合约）
- `premiumIndexKlines` — 溢价指数 K 线（仅合约）

## Python 脚本下载

仓库位置：`python/` 目录

### 安装

```bash
pip install -r python/requirements.txt
```

设置下载目录（可选，默认当前目录）：
```bash
export STORE_DIRECTORY=/path/to/data
```

### 下载 K 线

```bash
# 下载所有交易对的所有 K 线（从 2020-01-01 起）
python3 python/download-kline.py -t spot

# 下载指定交易对和间隔
python3 python/download-kline.py -t spot -s BTCUSDT ETHUSDT -i 1h -y 2024 -m 1

# 下载 USD-M 合约日数据
python3 python/download-kline.py -t um -i 1m -skip-monthly 1 -startDate 2024-01-01 -endDate 2024-02-02

# 带校验和下载
python3 python/download-kline.py -t spot -s BTCUSDT -i 1d -y 2024 -c 1
```

### 下载聚合交易

```bash
# 下载所有交易对的 aggTrades
python3 python/download-aggTrade.py -t spot

# 指定交易对和时间范围
python3 python/download-aggTrade.py -t spot -s BTCUSDT -startDate 2024-01-01 -endDate 2024-01-31
```

### 下载原始交易

```bash
python3 python/download-trade.py -t spot -s BTCUSDT -y 2024 -m 1
```

### 下载合约专属数据

仅支持 `um` 和 `cm`，不支持 `spot`：

```bash
# 指数价格 K 线
python3 python/download-futures-indexPriceKlines.py -t um -s BTCUSDT

# 标记价格 K 线
python3 python/download-futures-markPriceKlines.py -t um -s ETHUSDT -i 1w -y 2024

# 溢价指数 K 线
python3 python/download-futures-premiumIndexKlines.py -t cm -i 1m -skip-monthly 1 -startDate 2024-01-01 -endDate 2024-02-02
```

### 通用参数说明

| 参数 | 说明 | 默认值 | 必填 |
|:---:|-------|:-----:|:----:|
| `-t` | 市场类型: spot, um, cm | - | 是 |
| `-s` | 交易对符号，多个用空格分隔 | 全部 | 否 |
| `-i` | K 线间隔（klines 专用） | 全部 | 否 |
| `-y` | 年份，多个用空格分隔 | 2020~当前 | 否 |
| `-m` | 月份，多个用空格分隔 | 1~12 | 否 |
| `-d` | 具体日期 YYYY-MM-DD | 全部 | 否 |
| `-startDate` | 起始日期 YYYY-MM-DD | 2020-01-01 | 否 |
| `-endDate` | 结束日期 YYYY-MM-DD | 当前日期 | 否 |
| `-skip-monthly` | 1=跳过月度数据 | 0 | 否 |
| `-skip-daily` | 1=跳过每日数据 | 0 | 否 |
| `-folder` | 存储目录 | 当前目录/STORE_DIRECTORY | 否 |
| `-c` | 1=同时下载 CHECKSUM 文件 | 0 | 否 |

## Shell 脚本

仓库位置：`shell/` 目录

### 下载现货 K 线

```bash
bash shell/download-klines.sh
```

### 并发下载合约 K 线

```bash
# 设置 CM_OR_UM="um" 或 "cm" 后运行
bash shell/download-futures-klines-simultaneously.sh
```

### 获取所有交易对

保存交易对到文件（需要 `jq`）：
```bash
bash shell/fetch-all-trading-pairs.sh
# 生成: symbols.txt, um_symbols.txt, cm_symbols.txt
```

### 直接使用 curl/wget

```bash
# 月度 K 线
curl -O "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"

# 每日聚合交易
curl -O "https://data.binance.vision/data/spot/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2024-01-01.zip"

# 合约 K 线
wget "https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"
```

## 数据格式

### 目录结构

```
data/
├── spot/                    # 现货
│   └── {monthly|daily}/
│       ├── klines/{SYMBOL}/{interval}/
│       ├── aggTrades/{SYMBOL}/
│       └── trades/{SYMBOL}/
└── futures/
    ├── um/                  # USD-M 合约
    │   └── {monthly|daily}/
    │       ├── klines/{SYMBOL}/{interval}/
    │       ├── aggTrades/{SYMBOL}/
    │       ├── trades/{SYMBOL}/
    │       ├── indexPriceKlines/{SYMBOL}/{interval}/
    │       ├── markPriceKlines/{SYMBOL}/{interval}/
    │       └── premiumIndexKlines/{SYMBOL}/{interval}/
    └── cm/                  # COIN-M 合约
        └── ...(同上)
```

### URL 模板

**月度 K 线:**
```
https://data.binance.vision/data/{type}/{monthly|daily}/klines/{SYMBOL}/{interval}/{SYMBOL}-{interval}-{YEAR}-{MONTH}.zip
```

**月度 交易/聚合交易/合约专用 K 线:**
```
https://data.binance.vision/data/{type}/{monthly|daily}/{data_type}/{SYMBOL}/{SYMBOL}-{data_type}-{YEAR}-{MONTH}.zip
```

### K 线数据列

#### 现货 + USD-M 合约 Klines（来自 `api/v3/klines` / `fapi/v1/klines`）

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

#### COIN-M 合约 Klines（来自 `dapi/v1/klines`）

| 列 | 说明 |
|---|---|
| Open time | 开盘时间 |
| Open | 开盘价 |
| High | 最高价 |
| Low | 最低价 |
| Close | 收盘价 |
| Volume | 成交量（合约数量） |
| Close time | 收盘时间 |
| Base asset volume | 基础资产成交量 |
| Number of trades | 交易笔数 |
| Taker buy volume | 主动买入量 |
| Taker buy base asset volume | 主动买入基础资产量 |
| Ignore | 忽略 |

### 聚合交易列 (aggTrades)

| 列 | 说明 |
|---|---|
| Aggregate tradeId | 聚合交易 ID |
| Price | 价格 |
| Quantity | 数量 |
| First tradeId | 首笔交易 ID |
| Last tradeId | 末笔交易 ID |
| Timestamp | 时间戳 |
| Was the buyer the maker | 买方是否为 maker |
| Was the trade the best price match | 是否最佳价格匹配（仅现货） |

### 原始交易列 (trades)

| 列 | 现货 | USD-M 合约 | COIN-M 合约 |
|:----:|:----:|:----------:|:----------:|
| trade Id | ✓ | ✓ | ✓ |
| price | ✓ | ✓ | ✓ |
| qty | ✓ | ✓ | ✓ |
| quoteQty | ✓ | ✓ | - |
| baseQty | - | - | ✓ |
| time | ✓ | ✓ | ✓ |
| isBuyerMaker | ✓ | ✓ | ✓ |
| isBestMatch | ✓ | - | - |

### 支持的 K 线间隔

`1s`, `1m`, `3m`, `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `6h`, `8h`, `12h`, `1d`, `3d`, `1w`, `1mo`

> 注意：`1mo` 代替 `1M` 以兼容不区分大小写的文件系统。每日数据仅支持 `1s` ~ `1d` 的间隔。

## 校验和验证

每个 zip 文件有对应的 `.CHECKSUM` 文件（SHA256）：

```bash
# Linux
sha256sum -c BTCUSDT-1m-2024-01.zip.CHECKSUM

# macOS
shasum -a 256 -c BTCUSDT-1m-2024-01.zip.CHECKSUM
```

## 注意事项

1. **时间戳**: 2025-01-01 起现货数据时间戳单位为微秒（之前为毫秒）；合约数据始终为毫秒
2. **数据更新**: 每日数据次日更新，月度数据每月第一个周一更新
3. **校验和**: 每个 zip 文件有对应的 `.CHECKSUM` 文件
4. **更新记录**: 历史数据更新记录见 `updates/` 目录
5. **API 限制**: 下载属于静态文件托管，无 API 频率限制
6. **年份范围**: Python 脚本默认年份为 2017~2025

## 相关资源

- 详细 API 文档：见 `references/api.md`
- 使用示例：见 `references/examples.md`
