"""Build the Claude-app HTML (data embedded) from data.json: python3 tools/make_artifact.py /tmp/data.json /tmp/artifact.html
The output contains personal data: keep it OUTSIDE the repo and publish it only as a private Claude artifact."""
import json,sys,os
here=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(sys.argv[1]))
out=sys.argv[2]
assert not os.path.abspath(out).startswith(here), 'write the artifact outside the repo'
js=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
h=open(os.path.join(here,'app','tpl.html')).read().replace('__DATA__',js)
open(out,'w').write(h);print(out,len(h))
