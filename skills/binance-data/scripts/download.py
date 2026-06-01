#!/usr/bin/env python3
"""
Binance 公共数据下载工具
"""

import os
import sys
import json
import urllib.request
import urllib.error
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import List, Optional

# 常量
BASE_URL = "https://data.binance.vision/"
YEARS = ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"]
INTERVALS = [
    "1s",
    "1m",
    "3m",
    "5m",
    "15m",
    "30m",
    "1h",
    "2h",
    "4h",
    "6h",
    "8h",
    "12h",
    "1d",
    "3d",
    "1w",
    "1mo",
]
DAILY_INTERVALS = [
    "1s",
    "1m",
    "3m",
    "5m",
    "15m",
    "30m",
    "1h",
    "2h",
    "4h",
    "6h",
    "8h",
    "12h",
    "1d",
]
TRADING_TYPES = ["spot", "um", "cm"]
DATA_TYPES = ["klines", "aggTrades", "trades", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"]
FUTURES_ONLY_TYPES = ["indexPriceKlines", "markPriceKlines", "premiumIndexKlines"]


def get_all_symbols(trading_type: str) -> List[str]:
    """获取所有交易对符号"""
    urls = {
        "spot": "https://api.binance.com/api/v3/exchangeInfo",
        "um": "https://fapi.binance.com/fapi/v1/exchangeInfo",
        "cm": "https://dapi.binance.com/dapi/v1/exchangeInfo",
    }
    try:
        response = urllib.request.urlopen(urls[trading_type], timeout=10).read()
        data = json.loads(response)
        return sorted(
            [
                s["symbol"]
                for s in data.get("symbols", [])
                if s.get("status") == "TRADING"
            ]
        )
    except Exception as e:
        print(f"获取交易对失败：{e}")
        return []


def get_path(
    trading_type: str,
    data_type: str,
    time_period: str,
    symbol: str,
    interval: Optional[str] = None,
) -> str:
    """构建数据路径"""
    if trading_type == "spot":
        trading_type_path = "data/spot"
    else:
        trading_type_path = f"data/futures/{trading_type}"

    # klines 类型以及合约专属 K 线类型需要 interval 子目录
    if interval and data_type in ("klines", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"):
        return f"{trading_type_path}/{time_period}/{data_type}/{symbol.upper()}/{interval}/"
    return f"{trading_type_path}/{time_period}/{data_type}/{symbol.upper()}/"


def download_file(url: str, save_path: str, show_progress: bool = True) -> bool:
    """下载文件"""
    if os.path.exists(save_path):
        print(f"文件已存在：{save_path}")
        return True

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    try:
        dl_file = urllib.request.urlopen(url, timeout=30)
        length = dl_file.getheader("content-length")
        blocksize = max(4096, int(length) // 100) if length else 4096

        with open(save_path, "wb") as out_file:
            dl_progress = 0
            print(f"\n正在下载：{save_path}")

            while True:
                buf = dl_file.read(blocksize)
                if not buf:
                    break
                dl_progress += len(buf)
                out_file.write(buf)

                if show_progress and length:
                    done = int(50 * dl_progress / int(length))
                    sys.stdout.write(f"\r[{'#' * done}{'.' * (50 - done)}]")
                    sys.stdout.flush()

        print("\n下载完成!")
        return True
    except urllib.error.HTTPError as e:
        print(f"\n文件未找到：{url} (HTTP {e.code})")
        return False
    except Exception as e:
        print(f"\n下载失败：{e}")
        return False


def download_monthly_data(
    trading_type: str,
    data_type: str,
    symbols: List[str],
    intervals: Optional[List[str]] = None,
    years: Optional[List[str]] = None,
    months: Optional[List[int]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    folder: Optional[str] = None,
    checksum: bool = False,
) -> None:
    """下载月度数据"""
    years = years or YEARS
    months = months or list(range(1, 13))

    start = (
        datetime.strptime(start_date, "%Y-%m-%d").date()
        if start_date
        else date(int(YEARS[0]), 1, 1)
    )
    end = (
        datetime.strptime(end_date, "%Y-%m-%d").date()
        if end_date
        else datetime.now().date()
    )

    for symbol in symbols:
        print(f"\n{'=' * 60}\n交易对：{symbol}\n{'=' * 60}")

        # klines 和合约 K 线使用 interval，其余不用
        if data_type in ("klines", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"):
            intervals_to_use = intervals or ["1h"]
        else:
            intervals_to_use = [None]

        for interval in intervals_to_use:
            for year in years:
                for month in months:
                    current_date = date(int(year), month, 1)
                    if start <= current_date <= end:
                        path = get_path(
                            trading_type, data_type, "monthly", symbol, interval
                        )
                        if data_type in ("klines", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"):
                            file_name = f"{symbol.upper()}-{interval}-{year}-{month:02d}.zip"
                        else:
                            file_name = f"{symbol.upper()}-{data_type}-{year}-{month:02d}.zip"
                        url = BASE_URL + path + file_name
                        save_path = (
                            os.path.join(folder, path, file_name)
                            if folder
                            else os.path.join(os.getcwd(), path, file_name)
                        )
                        if not download_file(url, save_path):
                            continue

                        if checksum:
                            checksum_file = file_name + ".CHECKSUM"
                            checksum_url = BASE_URL + path + checksum_file
                            checksum_save = save_path + ".CHECKSUM"
                            download_file(checksum_url, checksum_save, show_progress=False)


def download_daily_data(
    trading_type: str,
    data_type: str,
    symbols: List[str],
    intervals: Optional[List[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    folder: Optional[str] = None,
    checksum: bool = False,
) -> None:
    """下载每日数据"""
    valid_intervals = [i for i in (intervals or DAILY_INTERVALS) if i in DAILY_INTERVALS]

    start = (
        datetime.strptime(start_date, "%Y-%m-%d").date()
        if start_date
        else date(2020, 1, 1)
    )
    end = (
        datetime.strptime(end_date, "%Y-%m-%d").date()
        if end_date
        else datetime.now().date()
    )

    current = start
    dates = []
    while current <= end:
        dates.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)

    for symbol in symbols:
        print(f"\n{'=' * 60}\n交易对：{symbol}\n{'=' * 60}")

        # klines 和合约 K 线使用 interval，其余不用
        if data_type in ("klines", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"):
            intervals_to_use = valid_intervals
        else:
            intervals_to_use = [None]

        for interval in intervals_to_use:
            for date_str in dates:
                path = get_path(trading_type, data_type, "daily", symbol, interval)
                if data_type in ("klines", "indexPriceKlines", "markPriceKlines", "premiumIndexKlines"):
                    file_name = f"{symbol.upper()}-{interval}-{date_str}.zip"
                else:
                    file_name = f"{symbol.upper()}-{data_type}-{date_str}.zip"
                url = BASE_URL + path + file_name
                save_path = (
                    os.path.join(folder, path, file_name)
                    if folder
                    else os.path.join(os.getcwd(), path, file_name)
                )
                if not download_file(url, save_path):
                    continue

                if checksum:
                    checksum_file = file_name + ".CHECKSUM"
                    checksum_url = BASE_URL + path + checksum_file
                    checksum_save = save_path + ".CHECKSUM"
                    download_file(checksum_url, checksum_save, show_progress=False)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Binance 公共数据下载工具")
    parser.add_argument(
        "-t", "--type", dest="trading_type", required=True, choices=TRADING_TYPES
    )
    parser.add_argument(
        "-d", "--data", dest="data_type", required=True, choices=DATA_TYPES
    )
    parser.add_argument("-s", "--symbols", nargs="+", help="交易对符号")
    parser.add_argument(
        "-i", "--intervals", nargs="+", default=["1h"], choices=INTERVALS
    )
    parser.add_argument("-y", "--years", nargs="+", choices=YEARS)
    parser.add_argument("-m", "--months", nargs="+", type=int, choices=range(1, 13))
    parser.add_argument("--start-date", dest="start_date")
    parser.add_argument("--end-date", dest="end_date")
    parser.add_argument("--startDate", dest="start_date")
    parser.add_argument("--endDate", dest="end_date")
    parser.add_argument("-f", "--folder")
    parser.add_argument("--daily", action="store_true")
    parser.add_argument("--monthly", action="store_true")
    parser.add_argument("--skip-monthly", dest="skip_monthly", type=int, choices=[0, 1], default=0)
    parser.add_argument("--skip-daily", dest="skip_daily", type=int, choices=[0, 1], default=0)
    parser.add_argument("-c", dest="checksum", type=int, choices=[0, 1], default=0)
    parser.add_argument("--list-symbols", action="store_true")

    args = parser.parse_args()

    # 合约专属数据类型校验
    if args.data_type in FUTURES_ONLY_TYPES and args.trading_type == "spot":
        print(f"错误: {args.data_type} 仅支持合约类型 (um, cm)，不支持 spot")
        sys.exit(1)

    if args.list_symbols:
        symbols = get_all_symbols(args.trading_type)
        print(f"\n{args.trading_type} 共有 {len(symbols)} 个交易对:")
        for i, s in enumerate(symbols, 1):
            print(f"{s:<15}", end="")
            if i % 5 == 0:
                print()
        return

    symbols = args.symbols or get_all_symbols(args.trading_type)[:10]
    print(
        f"交易类型：{args.trading_type}, 数据类型：{args.data_type}, 交易对数量：{len(symbols)}"
    )

    if (not args.daily or args.monthly) and args.skip_monthly == 0:
        print("\n>>> 开始下载月度数据")
        download_monthly_data(
            args.trading_type,
            args.data_type,
            symbols,
            args.intervals,
            args.years,
            args.months,
            args.start_date,
            args.end_date,
            args.folder,
            args.checksum,
        )

    if (args.daily or not args.monthly) and args.skip_daily == 0:
        print("\n>>> 开始下载每日数据")
        download_daily_data(
            args.trading_type,
            args.data_type,
            symbols,
            args.intervals,
            args.start_date,
            args.end_date,
            args.folder,
            args.checksum,
        )


if __name__ == "__main__":
    main()
