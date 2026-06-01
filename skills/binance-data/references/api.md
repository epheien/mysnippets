# Binance Data API 参考

## 数据源 URL

基础 URL: `https://data.binance.vision/`

### 目录结构

```
data/
├── spot/                    # 现货
│   ├── monthly/
│   │   ├── klines/{SYMBOL}/{interval}/
│   │   ├── aggTrades/{SYMBOL}/
│   │   └── trades/{SYMBOL}/
│   └── daily/
│       ├── klines/{SYMBOL}/{interval}/
│       ├── aggTrades/{SYMBOL}/
│       └── trades/{SYMBOL}/
└── futures/
    ├── um/                  # USD-M 合约
    │   ├── monthly/
    │   │   ├── klines/{SYMBOL}/{interval}/
    │   │   ├── aggTrades/{SYMBOL}/
    │   │   ├── trades/{SYMBOL}/
    │   │   ├── indexPriceKlines/{SYMBOL}/{interval}/
    │   │   ├── markPriceKlines/{SYMBOL}/{interval}/
    │   │   └── premiumIndexKlines/{SYMBOL}/{interval}/
    │   └── daily/
    │       └── ...(同上)
    └── cm/                  # COIN-M 合约
        ├── monthly/
        │   ├── klines/{SYMBOL}/{interval}/
        │   ├── aggTrades/{SYMBOL}/
        │   ├── trades/{SYMBOL}/
        │   ├── indexPriceKlines/{SYMBOL}/{interval}/
        │   ├── markPriceKlines/{SYMBOL}/{interval}/
        │   └── premiumIndexKlines/{SYMBOL}/{interval}/
        └── daily/
            ├── klines/{SYMBOL}/{interval}/
            ├── aggTrades/{SYMBOL}/
            ├── trades/{SYMBOL}/
            ├── indexPriceKlines/{SYMBOL}/{interval}/
            ├── markPriceKlines/{SYMBOL}/{interval}/
            └── premiumIndexKlines/{SYMBOL}/{interval}/
```

## API 端点

### 获取交易对信息

**现货**:
```bash
curl -s "https://api.binance.com/api/v3/exchangeInfo" | jq -r '.symbols | sort_by(.symbol) | .[] | .symbol'
```

**USD-M 合约**:
```bash
curl -s "https://fapi.binance.com/fapi/v1/exchangeInfo" | jq -r '.symbols | sort_by(.symbol) | .[] | .symbol'
```

**COIN-M 合约**:
```bash
curl -s "https://dapi.binance.com/dapi/v1/exchangeInfo" | jq -r '.symbols | sort_by(.symbol) | .[] | .symbol'
```

获取所有交易对（require jq）：
```bash
bash shell/fetch-all-trading-pairs.sh
# 生成: symbols.txt, um_symbols.txt, cm_symbols.txt
```

## 数据格式详情

### 现货 Klines

来源：`/api/v3/klines`。示例 CSV 行：
```csv
1735689600000000,4.15070000,4.15870000,4.15060000,4.15540000,539.23000000,1735693199999999,2240.39860900,13,401.82000000,1669.98121300,0
```

| 列 | 说明 |
|---|---|
| Open time | 开盘时间 (毫秒/微秒) |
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

### USD-M 合约 Klines

来源：`/fapi/v1/klines`。列与现货一致：
```csv
1499040000000,0.01634790,0.80000000,0.01575800,0.01577100,148976.11427815,1499644799999,2434.19055334,308,1756.87402397,28.46694368,17928899.62484339
```

### COIN-M 合约 Klines

来源：`/dapi/v1/klines`。注意 Volume 和最后几列的差异：
```csv
1591258320000,9640.7,9642.4,9640.6,9642.0,206,1591258379999,2.13660389,48,119,1.23424865,0
```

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

### 聚合交易 (aggTrades)

来源：现货 `/api/v3/aggTrades`，合约 `/fapi/v1/aggTrades`、`/dapi/v1/aggTrades`

```csv
0,0.20000000,50.00000000,0,0,1735689600010866,False,True
```

| 列 | 说明 | 现货 | 合约 |
|---|---|---|---|
| Aggregate tradeId | 聚合交易 ID | ✓ | ✓ |
| Price | 价格 | ✓ | ✓ |
| Quantity | 数量 | ✓ | ✓ |
| First tradeId | 首笔交易 ID | ✓ | ✓ |
| Last tradeId | 末笔交易 ID | ✓ | ✓ |
| Timestamp | 时间戳 | ✓ | ✓ |
| Was the buyer the maker | 买方是否为 maker | ✓ | ✓ |
| Was the trade the best price match | 是否最佳价格匹配 | ✓ | ✗ |

### 原始交易 (trades)

**现货**（来源：`/api/v3/historicalTrades`）:
```
trade Id,price,qty,quoteQty,time,isBuyerMaker,isBestMatch
```

**USD-M 合约**（来源：`/fapi/v1/trades`）:
```
trade Id,price,qty,quoteQty,time,isBuyerMaker
```

**COIN-M 合约**（来源：`/dapi/v1/trades`）:
```
trade Id,price,qty,baseQty,time,isBuyerMaker
```

## 时间戳说明

- **2025-01-01 之前**: 现货数据时间戳单位为毫秒
- **2025-01-01 起**: 现货数据时间戳单位为微秒
- **合约数据**: 始终为毫秒

## 支持的 K 线间隔

| 间隔 | 说明 | 月度 | 每日 |
|:----:|------|:----:|:----:|
| 1s | 1 秒 | ✓ | ✓ |
| 1m | 1 分钟 | ✓ | ✓ |
| 3m | 3 分钟 | ✓ | ✓ |
| 5m | 5 分钟 | ✓ | ✓ |
| 15m | 15 分钟 | ✓ | ✓ |
| 30m | 30 分钟 | ✓ | ✓ |
| 1h | 1 小时 | ✓ | ✓ |
| 2h | 2 小时 | ✓ | ✓ |
| 4h | 4 小时 | ✓ | ✓ |
| 6h | 6 小时 | ✓ | ✓ |
| 8h | 8 小时 | ✓ | ✓ |
| 12h | 12 小时 | ✓ | ✓ |
| 1d | 1 天 | ✓ | ✓ |
| 3d | 3 天 | ✓ | ✗ |
| 1w | 1 周 | ✓ | ✗ |
| 1mo | 1 月 | ✓ | ✗ |

## 校验和验证

每个 zip 文件都有对应的 `.CHECKSUM` 文件 (SHA256):

```bash
# Linux
sha256sum -c BTCUSDT-1h-2024-01.zip.CHECKSUM

# macOS
shasum -a 256 -c BTCUSDT-1h-2024-01.zip.CHECKSUM
```

## 更新记录

数据文件如有更新，记录在 `updates/` 目录中：

| 日期 | 文件 | 说明 |
|:----:|------|------|
| 2022-08-08 | `updates/2022-08-08_kline_updates.zip` | 修正不一致的 K 线数据 |
| 2022-04-21 | `updates/2022-04-21_aggregate_trade_updates.zip` | 对齐聚合交易数据格式变更 |
| 2022-10-04 | `updates/2022-10-04_aggregate_trade_updates.csv` | NCASHBTC 2017-12~2018-03 数据替换 |
