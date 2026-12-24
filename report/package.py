from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re
root=Path('..')
src=Path('UIR3.tex').read_text()
assert src.count('\\begin{tabular}')==src.count('\\end{tabular}')==22
assert src.count('\\includegraphics')==18 and src.count('\\VerbatimInput')==6
assert src.count('{')==src.count('}')
for path in re.findall(r'\{((?:fig|code)/[^{}]+)\}',src):assert Path(path).is_file(),path
tex=[Path('UIR3.tex'),*Path('fig').glob('*.png'),*Path('code').glob('*.txt')]
with ZipFile(root/'output/UIR3_LaTeX.zip','w',ZIP_DEFLATED) as z:
    for p in tex:z.write(p)
    z.writestr('README.txt','Основной файл UIR3.tex. Используйте XeLaTeX с полным TeX Live и шрифтами Libertinus. Папки fig и code оставьте рядом с исходником. PDF собран отдельно из тех же данных. При сборке в LaTeX переносы и нумерация страниц могут отличаться.\n')
with ZipFile(root/'output/UIR3_GPSS.zip','w',ZIP_DEFLATED) as z:
    for ext in ['gps','gpr','html']:
        for p in sorted(root.rglob('*.'+ext)):
            if p.name in ('Hyper25.gps','smo GGKE.gps','T95.137.1.gpr') or 'single' in p.parts:continue
            z.write(p,p.relative_to(root))
    for name in ['223/numbers.txt','UIR3_System1.txt','part2/31/Closed25.txt','part2/33/Open25.txt']:
        z.write(root/name,name)
    for p in ['supplement.py','mg.py']:z.write(p,'Python/'+p)
    z.writestr('README.txt','''УИР 3. Вариант 2/5. Мыц И. Е. и Рябов Г. А.
Файлы .gps открываются в GPSS World. Файлы .gpr содержат результаты, .html — сводные таблицы и графики.
Исходная СМО — UIR3_System1.gps. Задавайте START для 10, 50, 100, 200, 300, 500, 1000, 5000 и 10000 выходов, перед каждым прогоном CLEAR.
В каталогах 222–226 и part2/31–35 запуск выполняется через Command → Create Simulation. Все START уже в модели.
Для 223/T оставьте numbers.txt рядом с моделью. Использованы первые 300 интервалов из УИР1.
В 224 базовые данные экспоненциального обслуживания берутся из 223/P. В 226 данные K1 общие для двух серий.
Для 3.4 используйте HyperAlt.gps. Это проверенная версия на стандартных блоках GPSS.
В 3.5 EP и ED соответствуют закону Эрланга в У2, HP и HD — гиперэкспоненциальному. Вход P простейший, D детерминированный.
В архиве один экземпляр результата T95. Повторный идентичный отчёт не включён.
Дополнительные расчёты Python требуют NumPy. mg.py проверяет формулу M/G/1. supplement.py сохраняет узловые характеристики в extraC.npz и extraO.npz.
''')
for p in (root/'output').glob('*.zip'):
    with ZipFile(p) as z:
        assert z.testzip() is None
        print(p,len(z.namelist()),sum(x.endswith('.gpr') for x in z.namelist()),sum(x.endswith('.gps') for x in z.namelist()))
