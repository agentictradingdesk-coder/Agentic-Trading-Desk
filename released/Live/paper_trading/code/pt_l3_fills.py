"""pt_l3_fills.py (Live/paper_trading V1.0, L3, a LIVE4 helper, 1 Nov 2026): THE FILL, FEE AND PNL MODEL (one definition each).
  fills_at(bin, decision_t_us, after_te_us)  a decision fills in the FIRST PRICE bin whose exchange end te is after the decision
                                             (te > t: its trades come after the signal), and, for an exit, after its entry's bin (te >
                                             the entry te). Its known time te + KNOWN_LAG_US is then after the decision too: the fill is
                                             booked when the bin is known (the engine steps bins at known_us). A bin that is known after
                                             the decision but ENDED before it never fills: its price is from trades made before the
                                             signal (PLAN_SUMMARY: never fill at a price known before the signal)
  px_eff(px, order_side, slippage_bps)       slippage against the trade: a buy pays px (1 + s), a sell gets px (1 - s); s = bps / 10,000
  fee_usd(notional_usd, fee_bps)             fee bps of the fill's notional (USD at px_eff), on entry and on exit
  entry_fill / exit_fill                     the Fill of a decision in a bin: entry qty = size_usd / px_eff; exit qty = the entry's qty
  close_trade(strategy, entry, exit)         the trade: gross = qty (exit px_eff - entry px_eff) long, qty (entry - exit) short;
                                             fees = both fills' fees; net = gross - fees (profit always net of fees);
                                             net_bps = net / size_usd x 10,000
Fee and slippage bps are each strategy's settings (ASSUMPTION A1: no exchange's real schedule is claimed)."""
from pt_l0_base import Fill

BPS = 10_000.0


def order_side(side, action):
    """long entry buys, long exit sells; short entry sells, short exit buys"""
    buy = (action == 'entry') == (side == 'long')
    return 'buy' if buy else 'sell'


def fills_at(b, decision_t_us, after_te_us=None):
    return b.te_us > decision_t_us and (after_te_us is None or b.te_us > after_te_us)


def px_eff(px, side_of_order, slippage_bps):
    s = slippage_bps / BPS
    return px * (1.0 + s) if side_of_order == 'buy' else px * (1.0 - s)


def fee_usd(notional_usd, fee_bps):
    return notional_usd * fee_bps / BPS


def _fill(st, d, b, qty_of):
    os_ = order_side(st.side, d.action)
    pe = px_eff(b.px, os_, st.slippage_bps)
    qty = qty_of(pe)
    notional = qty * pe
    return Fill(st.strategy_id, d.coin, d.action, d.t_us, b.te_us, b.known_us, b.px, pe, os_, qty, notional, fee_usd(notional, st.fee_bps))


def entry_fill(st, d, b):
    return _fill(st, d, b, lambda pe: st.size_usd / pe)


def exit_fill(st, d, b, entry):
    return _fill(st, d, b, lambda pe: entry.qty)


def close_trade(st, metric, entry_d, entry, exit_d, exit_):
    gross = entry.qty * (exit_.px_eff - entry.px_eff)
    if st.side == 'short':
        gross = -gross
    fees = entry.fee_usd + exit_.fee_usd
    return {'strategy_id': st.strategy_id, 'strategy_type': st.strategy_type, 'metric': metric, 'coin': entry.coin, 'side': st.side, 'size_usd': st.size_usd,
            'entry_decision_us': entry_d.t_us, 'entry_reason': entry_d.reason, 'entry_value': entry_d.value,
            'entry_te_us': entry.te_us, 'entry_known_us': entry.known_us, 'entry_px': entry.px, 'entry_px_eff': entry.px_eff,
            'exit_decision_us': exit_d.t_us, 'exit_reason': exit_d.reason, 'exit_value': exit_d.value,
            'exit_te_us': exit_.te_us, 'exit_known_us': exit_.known_us, 'exit_px': exit_.px, 'exit_px_eff': exit_.px_eff,
            'qty': entry.qty, 'fee_bps': st.fee_bps, 'slippage_bps': st.slippage_bps,
            'gross_usd': gross, 'fees_usd': fees, 'net_usd': gross - fees, 'net_bps': (gross - fees) / st.size_usd * BPS}
