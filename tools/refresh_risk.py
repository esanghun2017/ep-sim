"""Rebuild the RISK data block in index.html from fresh prices (no personal numbers).
d  = last 251 daily returns, w = weekly (Friday) returns for 5 years.
Holdings in CAD (US stocks converted with CAD=X); last column = S&P 500 (^GSPC, USD).
Usage: python3 tools/refresh_risk.py   (run from the repo root)"""
import re, json, sys, pandas as pd, yfinance as yf
s = open('index.html', encoding='utf-8').read()
m = re.search(r'const RISK=(\{.*?\});\n', s, re.S)
T = json.loads(m.group(1))['T']
if len(sys.argv) > 1: T = sys.argv[1].split(',')   # optional new ticker list
CA = {'CNQ','CNR','ENB','RY','WPM','AEM','TRI','ATRL'}
Y = {t: ('FBTC.TO' if t == 'FBTC' else t + '.TO' if t in CA else t) for t in T}
px = yf.download(list(Y.values()) + ['^GSPC', 'CAD=X'], period='6y', auto_adjust=True, progress=False)['Close']
px = px[px['^GSPC'].notna()].ffill()
fx = px['CAD=X']
P = pd.DataFrame({t: px[y] * (1 if y.endswith('.TO') else fx) for t, y in Y.items()})
P['SPX'] = px['^GSPC']
P = P.dropna()
D = P.pct_change().dropna().iloc[-251:]
W = P.resample('W-FRI').last()
if W.index[-1] > P.index[-1]: W = W.iloc[:-1]          # drop unfinished week
W = W.pct_change().dropna().iloc[-262:]
r5 = lambda df: [[round(float(v), 5) for v in row] for row in df.values]
R = {'T': T, 'd_dates': [d.strftime('%Y-%m-%d') for d in D.index], 'd': r5(D),
     'w_dates': [d.strftime('%Y-%m-%d') for d in W.index], 'w': r5(W)}
s = s[:m.start(1)] + json.dumps(R, separators=(',', ':')) + s[m.end(1):]
open('index.html', 'w', encoding='utf-8').write(s)
print('RISK updated:', len(T), 'tickers | daily', R['d_dates'][0], '→', R['d_dates'][-1],
      '| weekly', R['w_dates'][0], '→', R['w_dates'][-1])
