from pathlib import Path
__file__=str(Path(__file__).resolve().parent/'build_enclosure.py')
exec(Path(__file__).read_text().split('for name,off,h in')[0],globals())
