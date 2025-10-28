#!/usr/bin/env python3
"""
ETH现货买入脚本 - 使用Binance API买入5美元ETH
适用于Linux环境运行
"""

import os
import sys
import time
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

# 直接从用户提供的密钥设置（在生产环境中建议使用环境变量）


def setup_binance_client():
    """设置Binance客户端"""
    try:
        client = Client(BINANCE_API_KEY, BINANCE_API_SECRET)
        print("✅ Binance客户端初始化成功")
        return client
    except Exception as e:
        print(f"❌ Binance客户端初始化失败: {e}")
        sys.exit(1)

def get_current_price(client, symbol):
    """获取当前价格"""
    try:
        ticker = client.get_symbol_ticker(symbol=f"{symbol}USDT")
        price = float(ticker['price'])
        print(f"✅ 当前{symbol}价格: ${price:.2f}")
        return price
    except BinanceAPIException as e:
        print(f"❌ 获取价格失败: {e}")
        sys.exit(1)

def calculate_quantity(usdt_amount, price, symbol):
    """计算买入数量"""
    quantity = usdt_amount / price
    print(f"🧮 计算买入数量: {usdt_amount} USDT / ${price:.2f} = {quantity:.8f} {symbol}")
    
    # ETH现货的最小交易数量通常是0.0001 ETH
    min_quantity = 0.0001
    if quantity < min_quantity:
        print(f"⚠️  数量 {quantity:.8f} {symbol} 低于最小交易数量 {min_quantity} {symbol}")
        print(f"💡 建议增加交易金额至至少 ${min_quantity * price:.2f}")
        sys.exit(1)
    
    # 格式化数量到正确精度（ETH通常4位小数）
    formatted_quantity = round(quantity, 4)
    print(f"✅ 格式化后数量: {formatted_quantity} {symbol}")
    return formatted_quantity

def place_market_buy_order(client, symbol, quantity):
    """下市价买入订单"""
    try:
        order = client.order_market_buy(
            symbol=f"{symbol}USDT",
            quantity=quantity
        )
        return order
    except BinanceAPIException as e:
        print(f"❌ API错误: {e}")
        sys.exit(1)
    except BinanceOrderException as e:
        print(f"❌ 订单错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 下单失败: {e}")
        sys.exit(1)

def get_account_balance(client, asset):
    """获取账户余额"""
    try:
        account = client.get_account()
        for balance in account['balances']:
            if balance['asset'] == asset:
                return float(balance['free'])
        return 0.0
    except BinanceAPIException as e:
        print(f"❌ 获取账户余额失败: {e}")
        return None

def main():
    print("🚀 开始执行ETH现货买入订单...")
    print("=" * 50)
    
    # 交易参数
    symbol = "ETH"
    usdt_amount = 5.0  # 5美元
    
    print(f"📊 交易参数:")
    print(f"   交易对: {symbol}USDT")
    print(f"   交易类型: 现货市场订单")
    print(f"   金额: {usdt_amount} USDT")
    print(f"   网络: 币安现货主网")
    print()
    
    # 设置客户端
    client = setup_binance_client()
    
    # 获取当前价格
    current_price = get_current_price(client, symbol)
    
    # 计算买入数量
    quantity = calculate_quantity(usdt_amount, current_price, symbol)
    
    # 显示订单详情
    print(f"\n📤 准备提交买入订单:")
    print(f"   方向: BUY")
    print(f"   类型: MARKET")
    print(f"   数量: {quantity} {symbol}")
    print(f"   约合金额: ${usdt_amount:.2f} USDT")
    
    # 确认执行
    print(f"\n⚠️  注意: 这是真实交易环境，将使用真实资金!")
    print("正在执行订单...")
    
    # 执行订单
    order_result = place_market_buy_order(client, symbol, quantity)
    
    # 显示订单结果
    print(f"\n🎉 订单执行成功!")
    print(f"   订单ID: {order_result['orderId']}")
    print(f"   状态: {order_result['status']}")
    print(f"   成交数量: {float(order_result['executedQty']):.6f} {symbol}")
    print(f"   累计成交金额: ${float(order_result['cummulativeQuoteQty']):.2f} USDT")
    
    # 获取更新后的余额
    print(f"\n📋 获取账户余额更新...")
    eth_balance = get_account_balance(client, 'ETH')
    usdt_balance = get_account_balance(client, 'USDT')
    
    if eth_balance is not None:
        print(f"   ETH余额: {eth_balance:.6f} ETH")
    if usdt_balance is not None:
        print(f"   USDT余额: {usdt_balance:.2f} USDT")
    
    print(f"\n✅ ETH现货买入操作完成!")
    print("=" * 50)

if __name__ == "__main__":
    main()
