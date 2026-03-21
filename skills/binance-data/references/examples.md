# Binance Data 使用示例

## 命令行下载

### 基础示例

```bash
# 下载 BTCUSDT 现货 1 小时 K 线 2024 年 1 月数据
python3 scripts/download.py -t spot -d klines -s BTCUSDT -i 1h -y 2024 -m 1

# 下载 ETHUSDT 每日 K 线 2024 年全年
python3 scripts/download.py -t spot -d klines -s ETHUSDT -i 1d -y 2024 --daily

# 下载多个交易对
python3 scripts/download.py -t spot -d klines -s BTCUSDT ETHUSDT BNBUSDT -i 1h -y 2024

# 下载合约数据
python3 scripts/download.py -t um -d klines -s BTCUSDT -i 1h -y 2024

# 下载聚合交易数据
python3 scripts/download.py -t spot -d aggTrades -s BTCUSDT -y 2024 -m 1

# 指定日期范围
python3 scripts/download.py -t spot -d klines -s BTCUSDT -i 1d --start-date 2024-01-01 --end-date 2024-03-31

# 指定保存目录
python3 scripts/download.py -t spot -d klines -s BTCUSDT -i 1h -y 2024 -f /data/binance

# 列出所有交易对
python3 scripts/download.py -t spot -d klines --list-symbols
```

## 直接使用 curl/wget

```bash
# 月度 K 线
curl -O "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01.zip"

# 每日 K 线
wget "https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1h/BTCUSDT-1h-2024-01-15.zip"

# 聚合交易
curl -O "https://data.binance.vision/data/spot/monthly/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2024-01.zip"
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

### 读取数据

```python
import zipfile
import pandas as pd
from io import BytesIO

# 读取 zip 中的 CSV 数据
with zipfile.ZipFile('BTCUSDT-1h-2024-01.zip', 'r') as z:
    csv_name = z.namelist()[0]
    df = pd.read_csv(z.open(csv_name), header=None)
    df.columns = ['open_time', 'open', 'high', 'low', 'close', 'volume', 
                  'close_time', 'quote_volume', 'trades', 
                  'taker_buy_base', 'taker_buy_quote', 'ignore']

print(df.head())
```

### 批量下载脚本

```python
from datetime import datetime, timedelta

symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT']
start = datetime(2024, 1, 1)
end = datetime(2024, 12, 31)

current = start
while current <= end:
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
    
    # 移动到下个月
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

# 验证
sha256sum -c BTCUSDT-1h-2024-01.zip.CHECKSUM
```
