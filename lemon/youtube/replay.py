import gzip,json,runpy
from pathlib import Path
Path('candles').mkdir(exist_ok=True)
for k in ('archive','recent'):
 f='KXYTVIEWSW'+k+'.json'
 Path(f).write_bytes(gzip.open(f+'.gz').read())
for f,data in json.load(gzip.open('quotes.json.gz')).items():
 assert Path(f).parent==Path('candles') and Path(f).suffix=='.json'
 Path(f).write_text(json.dumps(data))
runpy.run_path('youtube.py')
runpy.run_path('check.py')
