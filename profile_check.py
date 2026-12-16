"""Exercise the sample import and linked experiment in an isolated session."""
from pathlib import Path
from tempfile import TemporaryDirectory
from main import Lab
from model import summary
from rednote import interest_profile

root = Path(__file__).resolve().parent
if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        lab = Lab(Path(tmp)/'session.json')
        sample = root/'samples/demo.csv'
        lab.post('/rednote',dict(v='0', action='import',csv=sample.read_text(encoding='utf8')))
        p = interest_profile(lab.notebook)
        print(sample.name, len(lab.notebook.rows), p['total'], p['weights'])
        for source in ('equal10','rednote'):
            lab.post('/run',dict(source=source, favorite=p['top'], steps=300,
                                 repeats=20, rate=30, seed=42, v='1'))
            print(source)
            for key,score,sd,likes,coverage in summary(lab.rows):
                print(f'{key} {score:.2f} {likes:.2f}%')
