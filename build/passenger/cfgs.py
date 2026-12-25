# one JSON file per aircraft type in cfg/, plus cfg/_common.json
import os,json
HERE=os.path.dirname(os.path.abspath(__file__))
def load():
    C=json.load(open(HERE+'/cfg/_common.json')); C['types']={f[:-5]:json.load(open(HERE+'/cfg/'+f)) for f in sorted(os.listdir(HERE+'/cfg')) if f.endswith('.json') and not f.startswith('_')}; return C
