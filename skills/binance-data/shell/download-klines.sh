#!/bin/bash

# This is a simple script to download klines by given parameters.

# Check prerequisites
if ! command -v wget &>/dev/null; then
  echo "Error: wget is required. Install it via: brew install wget (macOS) or apt-get install wget (Linux)"
  exit 1
fi

symbols=("BNBUSDT" "BTCUSDT") # add symbols here to download
intervals=("1m" "3m" "5m" "15m" "30m" "1h" "2h" "4h" "6h" "8h" "12h" "1d" "3d" "1w" "1mo")
years=("2017" "2018" "2019" "2020" "2021" "2022" "2023" "2024" "2025")
months=(01 02 03 04 05 06 07 08 09 10 11 12)

baseurl="https://data.binance.vision/data/spot/monthly/klines"

for symbol in ${symbols[@]}; do
  for interval in ${intervals[@]}; do
    for year in ${years[@]}; do
      for month in ${months[@]}; do
        url="${baseurl}/${symbol}/${interval}/${symbol}-${interval}-${year}-${month}.zip"
        response=$(wget --server-response -q --content-on-error=off "${url}" 2>&1 | awk 'NR==1{print $2}')
        if [ "${response}" == '404' ]; then
          echo "File not exist: ${url}"
          rm -f "${symbol}-${interval}-${year}-${month}.zip"
        else
          echo "downloaded: ${url}"
        fi
      done
    done
  done
done  
