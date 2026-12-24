"""Read GPSS World reports for UIR3 System 1. Run with python3 read_reports.py."""
import re
from pathlib import Path


def read_report(path):
    raw = path.read_bytes()
    report = raw[raw.index(b'{\\rtf'):].decode('cp1251').replace(r'\par', '')
    def fields(pattern):
        match = re.search(r'^[ \t]*' + pattern, report, re.M)
        if not match:
            raise ValueError(f'{path.name}: missing {pattern}')
        return match.groups()

    def count(label, block):
        return int(fields(fr'{label}\s+\d+\s+{block}\s+(\d+)')[0])

    start, end = fields(r'START TIME[^\n]*\n\s*([\d.]+)\s+([\d.]+)')
    arrivals = count('ARRIVALS', 'GENERATE')
    served = count('SERVED', 'TABULATE')
    lost = count('LOST', 'TERMINATE')
    if arrivals != count('PATHA','TEST') + count('PATHB','TEST') or arrivals < served + lost:
        raise ValueError(f'{path.name}: inconsistent counts')
    util = [float(fields(fr'{name}\s+\d+\s+([\d.]+)')[0])
            if re.search(fr'^[ \t]*{name}\s+\d+\s+[\d.]+',report,re.M) else 0.0
            for name in ('SERVERA','SERVERB')]
    times = [value for name in ('WAITTIME','STAYTIME')
             for value in fields(fr'{name}\s+([\d.]+)\s+([\d.]+)')]
    return (served+lost, start, end, arrivals, served, lost, arrivals-served-lost,
            round(lost/arrivals,6), *util, round(sum(util)/2,4), *times, path.name)


if __name__ == '__main__':
    print('N Start End Arrivals Served Lost Remaining P_loss UtilA UtilB UtilMean Wait SD_wait Stay SD_stay File')
    for row in sorted(read_report(p) for p in Path(__file__).parent.rglob('*') if p.suffix.lower()=='.gpr'):
        print(*row)
