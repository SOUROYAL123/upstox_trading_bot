import pytest
from src.execution.trade_executor import TradeExecutor
from src.execution.order_manager import OrderManager
from src.api.upstox_client import UpstoxClient
from src.api.zerodha_client import ZerodhaClient
from src.config.settings import Config

@pytest.fixture
def setup_trade_executor():
    config = Config()
    upstox_client = UpstoxClient(config)
    zerodha_client = ZerodhaClient(config)
    order_manager = OrderManager(upstox_client, zerodha_client)
    trade_executor = TradeExecutor(order_manager)
    return trade_executor

def test_execute_buy_order(setup_trade_executor):
    trade_executor = setup_trade_executor
    signal = {
        'symbol': 'RELIANCE',
        'action': 'BUY',
        'entry_price': 2400,
        'quantity': 1
    }
    result = trade_executor.execute_order(signal)
    assert result['success'] == True
    assert result['order_id'] is not None

def test_execute_sell_order(setup_trade_executor):
    trade_executor = setup_trade_executor
    signal = {
        'symbol': 'RELIANCE',
        'action': 'SELL',
        'entry_price': 2500,
        'quantity': 1
    }
    result = trade_executor.execute_order(signal)
    assert result['success'] == True
    assert result['order_id'] is not None

def test_order_manager_integration(setup_trade_executor):
    trade_executor = setup_trade_executor
    signal = {
        'symbol': 'TCS',
        'action': 'BUY',
        'entry_price': 3500,
        'quantity': 2
    }
    result = trade_executor.execute_order(signal)
    assert result['success'] == True
    assert result['order_id'] is not None
    assert trade_executor.order_manager.get_order_status(result['order_id']) == 'completed'