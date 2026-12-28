"""V1.6 (Scribe, 9 Dec 2026; the owner): coin events dated by the exchange (nc_l3_calendar.coin_events), on titles seen in the real feed."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
from nc_l3_calendar import coin_events  # noqa: E402

US = 10**6
def row(src, title, known=1765000000):
    return dict(source=src, title=title, known_at_utc=known * US, url='u')
COINS = {'HYPE', 'TRX', 'BTC'}

def test_dated_delisting_named_coins():
    ev = coin_events([row('binance_cms', '[DELISTING] Binance Will Delist GLMR, GNS, HEI, MOVR on 2026-12-22')], COINS, 0, 'binance_cms', 'binance_futures')
    assert len(ev) == 1 and ev[0]['coin'] == 'GLMR,GNS,HEI,MOVR' and ev[0]['stream'] == 'CRYPTO' and 'day only' in ev[0]['name']

def test_postponed_replaces_earlier_day():
    ev = coin_events([row('binance_cms', '[DELISTING] Binance Margin And Loans Will Delist GLMR, PORTO on 2026-12-11', 1),
                      row('binance_cms', '[DELISTING] Binance Margin and Loans Delisting of GLMR and PORTO Postponed to 2026-12-14', 2)], COINS, 0, 'binance_cms', 'binance_futures')
    assert len(ev) == 1 and 'Postponed' in ev[0]['name']

def test_stocks_and_undated_left_out():
    ev = coin_events([row('binance_cms', '[new-listing] Binance Will Add 3 bStocks Tokenized Securities as Collateral Assets - 2026-12-09'),
                      row('binance_cms', '[maintenance] Binance Will Support Scheduled Upgrade for U.S. Stock Trading Services - 2026-12-12'),
                      row('binance_cms', '[latest-news] Introducing Strategy Hub on Binance AI Pro'),
                      row('binance_cms', '[maintenance] Binance Will Support the Fusionist (ACE) BEP20 Contract Swap')], COINS, 0, 'binance_cms', 'binance_futures')
    assert ev == []

def test_ours_first_and_network_upgrade():
    ev = coin_events([row('binance_cms', '[new-listing] Binance Futures Will Launch USDⓈ-Margined HYPEUSDC and TRXUSDC Perpetual Contracts (2026-11-11)'),
                      row('binance_cms', '[maintenance] Wallet Maintenance for Tron Network (TRX) - 2026-11-26')], COINS, 0, 'binance_cms', 'binance_futures')
    assert [e['coin'] for e in ev] == ['HYPE,TRX', 'TRX']

def test_futures_delivery_exact_time_and_share_tokens_out():
    ev = coin_events([row('binance_futures', 'binance_futures MOVRUSDT deliveryDate: 4133404800000 -> 1797238800000'),
                      row('binance_futures', 'binance_futures ANTHROPICUSDT deliveryDate: 4133404800000 -> 1794913200000'),
                      row('binance_futures', 'binance_futures BTCUSDT deliveryDate: 1797238800000 -> 4133404800000')], COINS, 0, 'binance_cms', 'binance_futures')
    assert len(ev) == 1 and ev[0]['coin'] == 'MOVR' and ev[0]['release_us'] == 1797238800000 * 1000


# the venues' public lists (nc_l3_venues), on titles seen in the real list on 9 Dec 2026; no network: get is a stub
import nc_l3_venues as VE  # noqa: E402

def item(title, pub=1796000000000, start=0, url='', tags=()):
    return dict(title=title, publishTime=pub, startDateTimestamp=start, url=url, tags=list(tags))

def test_venue_time_in_title_and_day_only():
    ev = VE.parse([item('Bybit Alpha to Delist 1 Token(s) on Aug 21, 2026, 11:00AM UTC'), item('Delisting of VANRY on Aug 18, 2026')], 'delisting', 'bybit_announcements', {'VANRY'})
    assert [e['release_us'] for e in ev] == [1787310000 * US, 1787011200 * US] and 'day only' in ev[1]['name'] and ev[1]['coin'] == 'VANRY'

def test_venue_upgrade_time_from_notice_and_tradfi_out():
    page = '<p>the BNB Smart Chain (BSC) v1.8.2 Network Upgrade, which is expected to take place on <strong>Dec 8, 2026, 02:30AM UTC</strong>. Deposits stop from Dec 8, 2026, 02:15AM UTC</p>'
    ev = VE.parse([item('Bybit to Support BNB Smart Chain (BSC) v1.8.2 Network Upgrade', url='https://x/a1'),
                   item('[Important] Updates to Portfolio Margin Risk Parameters for ANT', url='https://x/a2'),
                   item('New listing: Listing of DAMDUSDT on Bybit TradFi Perpetual on Dec 8, 2026, 11:00AM UTC')], 'upgrade', 'bybit_announcements', {'BNB'},
                  get=lambda u: page, budget=[5])
    assert len(ev) == 1 and ev[0]['release_us'] == 1796697000 * US and ev[0]['coin'].startswith('BNB')

def test_venue_no_time_left_out():
    assert VE.parse([item('Bybit to Support Polygon (POL) v2.11.0 Network Upgrade', start=1767225600000)], 'upgrade', 'bybit_announcements', set(), get=lambda u: 'no date here', budget=[0]) == []
