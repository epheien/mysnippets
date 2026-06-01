# Binance Data 使用示例

## 配置

```bash
# 安装依赖
pip install -r python/requirements.txt

# 设置默认下载目录（可选）
export STORE_DIRECTORY=/data/binance
```

## 下载 K 线数据

### 基础用法

```bash
# 下载 BTCUSDT 现货 1 小时 K 线 2024 年 1 月
python3 python/download-kline.py -t spot -s BTCUSDT -i 1h -y 2024 -m 1

# 下载多个交易对
python3 python/download-kline.py -t spot -s BTCUSDT ETHUSDT BNBUSDT -i 1h -y 2024

# 下载所有交易对（不指定 -s 则下载全部）
python3 python/download-kline.py -t spot -i 1d
```

### 时间范围

```bash
# 指定日期范围
python3 python/download-kline.py -t spot -s BTCUSDT -i 1d -startDate 2024-01-01 -endDate 2024-03-31

# 跳过月度/每日数据
python3 python/download-kline.py -t um -i 1m -skip-monthly 1 -startDate 2024-01-01 -endDate 2024-02-02
```

### 合约数据

```bash
# USD-M 合约
python3 python/download-kline.py -t um -s BTCUSDT -i 1h -y 2024

# COIN-M 合约
python3 python/download-kline.py -t cm -s BTCUSD_PERP -i 1h -y 2024
```

### 下载校验和

```bash
python3 python/download-kline.py -t spot -s BTCUSDT -i 1d -y 2024 -c 1
```

## 下载聚合交易

```bash
# 现货 aggTrades
python3 python/download-aggTrade.py -t spot -s BTCUSDT -y 2024 -m 1

# 指定日期范围
python3 python/download-aggTrade.py -t spot -s BTCUSDT -startDate 2024-01-01 -endDate 2024-01-31

# 合约 aggTrades
python3 python/download-aggTrade.py -t um -s BTCUSDT -y 2024
```

## 下载原始交易

```bash
# 现货 trades
python3 python/download-trade.py -t spot -s BTCUSDT -y 2024 -m 1

# USD-M 合约 trades
python3 python/download-trade.py -t um -s BTCUSDT -skip-monthly 1 -startDate 2024-01-01 -endDate 2024-01-07
```

## 下载合约专属数据

仅支持 `um` 和 `cm`，不支持 `spot`：

```bash
# 指数价格 K 线
python3 python/download-futures-indexPriceKlines.py -t um -s BTCUSDT

# 标记价格 K 线
python3 python/download-futures-markPriceKlines.py -t um -s ETHUSDT BTCUSDT -i 1w -y 2024 -m 02 12 -c 1

# 溢价指数 K 线
python3 python/download-futures-premiumIndexKlines.py -t cm -i 1m -skip-monthly 1 -startDate 2024-01-01 -endDate 2024-02-02
```

## Shell 脚本

```bash
# 下载现货月度 K 线（在脚本中配置交易对和间隔）
bash shell/download-klines.sh

# 并发下载合约月度 K 线
# 编辑脚本设置 CM_OR_UM="um" 或 "cm"
bash shell/download-futures-klines-simultaneously.sh

# 获取所有交易对（需要 jq）
bash shell/fetch-all-trading-pairs.sh
```

## 直接使用 curl/wget

```bash
# 月度 K 线
curl -O "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"

# 每日 K 线
wget "https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01-15.zip"

# 聚合交易
curl -O "https://data.binance.vision/data/spot/monthly/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2024-01.zip"

# 原始交易
curl -O "https://data.binance.vision/data/spot/monthly/trades/BTCUSDT/BTCUSDT-trades-2024-01.zip"

# 指数价格 K 线（合约）
curl -O "https://data.binance.vision/data/futures/um/monthly/indexPriceKlines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"
```

## Python 代码示例

### 基础下载

```python
import urllib.request

# 下载现货月度 K 线
url = "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"
urllib.request.urlretrieve(url, "BTCUSDT-1h-2024-01.zip")

# 下载合约每日 K 线
url = "https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01-15.zip"
urllib.request.urlretrieve(url, "BTCUSDT-1h-2024-01-15.zip")
```

### 读取 K 线数据

```python
import zipfile
import pandas as pd
from io import BytesIO

with zipfile.ZipFile('BTCUSDT-1h-2024-01.zip', 'r') as z:
    csv_name = z.namelist()[0]
    df = pd.read_csv(z.open(csv_name), header=None)
    df.columns = [
        'open_time', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_volume', 'trades',
        'taker_buy_base', 'taker_buy_quote', 'ignore'
    ]

print(df.head())
```

### 读取聚合交易数据

```python
import zipfile
import pandas as pd

with zipfile.ZipFile('BTCUSDT-aggTrades-2024-01.zip', 'r') as z:
    csv_name = z.namelist()[0]
    df = pd.read_csv(z.open(csv_name), header=None)
    df.columns = [
        'agg_trade_id', 'price', 'quantity', 'first_trade_id',
        'last_trade_id', 'timestamp', 'was_buyer_maker', 'was_best_price_match'
    ]

print(df.head())
```

### 批量下载

```python
import urllib.request
from datetime import datetime

symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT']
current = datetime(2024, 1, 1)

while current <= datetime(2024, 12, 31):
    year = current.year
    month = current.month

    for symbol in symbols:
        url = f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/1h/{symbol}-1h-{year}-{month:02d}.zip"
        filename = f"{symbol}-1h-{year}-{month:02d}.zip"

        try:
            urllib.request.urlretrieve(url, filename)
            print(f"下载完成：{filename}")
        except Exception as e:
            print(f"下载失败 {filename}: {e}")

    if month == 12:
        current = datetime(year + 1, 1, 1)
    else:
        current = datetime(year, month + 1, 1)
```

## 解压和查看

```bash
# 查看 zip 内容
unzip -l BTCUSDT-1h-2024-01.zip

# 解压
unzip BTCUSDT-1h-2024-01.zip

# 直接查看内容
unzip -p BTCUSDT-1h-2024-01.zip | head -5
```

## 数据验证

```bash
# 下载校验和文件
curl -O "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip.CHECKSUM"

# 验证（Linux）
sha256sum -c BTCUSDT-1h-2024-01.zip.CHECKSUM

# 验证（macOS）
shasum -a 256 -c BTCUSDT-1h-2024-01.zip.CHECKSUM
```

## 使用 `download.py` 一站式工具

仓库提供了 `scripts/download.py` 作为一站式下载工具，统一了所有数据类型的下载：

```bash
# K 线
python3 scripts/download.py -t spot -d klines -s BTCUSDT -i 1h -y 2024 -m 1

# 聚合交易
python3 scripts/download.py -t spot -d aggTrades -s BTCUSDT -y 2024 --daily --start-date 2024-01-01 --end-date 2024-01-07

# 查看所有交易对
python3 scripts/download.py -t spot -d klines --list-symbols
```
