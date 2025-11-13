import pytest
from src.api.upstox_client import UpstoxClient
from src.api.zerodha_client import ZerodhaClient

@pytest.fixture
def upstox_client():
    return UpstoxClient(api_key='test_api_key', api_secret='test_api_secret')

@pytest.fixture
def zerodha_client():
    return ZerodhaClient(api_key='test_api_key', api_secret='test_api_secret')

def test_upstox_client_initialization(upstox_client):
    assert upstox_client is not None
    assert upstox_client.api_key == 'test_api_key'
    assert upstox_client.api_secret == 'test_api_secret'

def test_zerodha_client_initialization(zerodha_client):
    assert zerodha_client is not None
    assert zerodha_client.api_key == 'test_api_key'
    assert zerodha_client.api_secret == 'test_api_secret'

def test_upstox_client_authentication(upstox_client):
    response = upstox_client.authenticate()
    assert response['success'] is True

def test_zerodha_client_authentication(zerodha_client):
    response = zerodha_client.authenticate()
    assert response['success'] is True

def test_upstox_get_market_data(upstox_client):
    market_data = upstox_client.get_market_data(['RELIANCE', 'TCS'])
    assert 'RELIANCE' in market_data
    assert 'TCS' in market_data

def test_zerodha_get_market_data(zerodha_client):
    market_data = zerodha_client.get_market_data(['INFY', 'HDFCBANK'])
    assert 'INFY' in market_data
    assert 'HDFCBANK' in market_data