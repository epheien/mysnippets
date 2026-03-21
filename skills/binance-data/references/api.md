# Binance Data API 参考

## 数据源 URL

基础 URL: `https://data.binance.vision/`

### 路径结构

```
data/
├── spot/                    # 现货数据
│   ├── monthly/            # 月度数据
│   │   ├── klines/         # K 线
│   │   ├── aggTrades/      # 聚合交易
│   │   └── trades/         # 原始交易
│   └── daily/              # 每日数据
│       ├── klines/
│       ├── aggTrades/
│       └── trades/
└── futures/
    ├── um/                 # USD-M 合约
    │   ├── monthly/
    │   └── daily/
    └── cm/                 # COIN-M 合约
        ├── monthly/
        └── daily/
```

## API 端点

### 获取交易对信息

**现货**:
```bash
curl -s "https://api.binance.com/api/v3/exchangeInfo" | jq '.symbols[].symbol'
```

**USD-M 合约**:
```bash
curl -s "https://fapi.binance.com/fapi/v1/exchangeInfo" | jq '.symbols[].symbol'
```

**COIN-M 合约**:
```bash
curl -s "https://dapi.binance.com/dapi/v1/exchangeInfo" | jq '.symbols[].symbol'
```

## 数据格式详情

### Klines CSV 列

```
Open time,Open,High,Low,Close,Volume,Close time,Quote asset volume,Number of trades,Taker buy base asset volume,Taker buy quote asset volume,Ignore
```

示例数据:
```csv
1704067200000,42283.58,42554.57,42261.02,42475.23,1271.68108,1704070799999,53957248.97,47134,682.57581,28957416.82,0
```

### AggTrades CSV 列

```
Aggregate tradeId,Price,Quantity,First tradeId,Last tradeId,Timestamp,Was the buyer the maker,Wass the trade the best price match
```

### Trades CSV 列

**现货**:
```
trade Id,price,qty,quoteQty,time,isBuyerMaker,isBestMatch
```

**USD-M 合约**:
```
trade Id,price,qty,quoteQty,time,isBuyerMaker
```

**COIN-M 合约**:
```
trade Id,price,qty,baseQty,time,isBuyerMaker
```

## 时间戳说明

- **2025-01-01 之前**: 现货数据时间戳单位为毫秒
- **2025-01-01 起**: 现货数据时间戳单位为微秒
- **合约数据**: 始终为毫秒

## 支持的 K 线间隔

| 间隔 | 说明 |
|------|------|
| 1s | 1 秒 |
| 1m | 1 分钟 |
| 3m | 3 分钟 |
| 5m | 5 分钟 |
| 15m | 15 分钟 |
| 30m | 30 分钟 |
| 1h | 1 小时 |
| 2h | 2 小时 |
| 4h | 4 小时 |
| 6h | 6 小时 |
| 8h | 8 小时 |
| 12h | 12 小时 |
| 1d | 1 天 |
| 3d | 3 天 |
| 1w | 1 周 |
| 1mo | 1 月 |

## 校验和验证

每个 zip 文件都有对应的 `.CHECKSUM` 文件 (SHA256):

```bash
# Linux
sha256sum -c BTCUSDT-1h-2024-01.zip.CHECKSUM

# macOS
shasum -a 256 -c BTCUSDT-1h-2024-01.zip.CHECKSUM
```
