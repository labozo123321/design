"""hear.py embed TAKES EMB.json | hear.py hear TAKES EMB.json HEARD.json     film/takes.py on this film's script"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script
sys.path.append(os.path.join(HERE, "../film"))
import takes
dict(embed=takes.embed, hear=takes.hear)[sys.argv[1]](*sys.argv[2:])
