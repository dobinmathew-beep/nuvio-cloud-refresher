"""Restore/migrate the published seed atomically; never replace newer matching-policy data."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,json,re,tempfile
ROOT=Path(__file__).resolve().parent;D=ROOT/'data';D.mkdir(exist_ok=True)
FILES=['catalogs.json','metadata.json','status.json','matches.json','candidates.json','sources.json','unmatched.json','physical.json']
POLICY='imdb-tmdb-tvmaze-v4-provider-metadata'
LEGACY_POLICY='tmdb-tvmaze-v3'
BOOTSTRAP_POLICY='tmdb-tvmaze-v2'
try:status=json.loads((D/'status.json').read_text())
except Exception:status={}
# The published bootstrap is a metadata-policy migration seed. Release policy evolves independently; do not downgrade newer committed data to this older seed.
if not (D/'catalogs.json').exists() or not status.get('releasePolicy'):
 with tempfile.TemporaryDirectory() as staging:
  stage=Path(staging)
  def one(name):
   b=subprocess.check_output(['curl','-fsSL','--retry','1','--connect-timeout','15','--max-time','120','https://dobins-indian-catalog.quickfield138.chatgpt.site/bootstrap/'+name]);obj=json.loads(b);(stage/name).write_bytes(b);return name,obj
  with ThreadPoolExecutor(max_workers=4) as p:objects=dict(p.map(one,FILES))
  catalogs=objects['catalogs.json'];metadata=objects['metadata.json'];assert len(catalogs)==8 and all(catalogs.values())
  assert objects['status.json'].get('metadataPolicy') in (BOOTSTRAP_POLICY,LEGACY_POLICY,POLICY) and objects['status.json'].get('releasePolicy')=='ott-or-confirmed-physical-v1','Published migration snapshot is not ready; keep last-good data'
  for ms in catalogs.values():
   for m in ms:
    assert re.fullmatch(r'(?:tt\d+|(?:tmdb|tvmaze):\d+)',m['id']) and m['type'] in ('movie','series')
    key=m['id'] if m['id'].startswith('tt') else m['type']+'|'+m['id'];assert key in metadata
  # Validation completes before any committed snapshot is touched.
  for n in FILES:
   temp=D/(n+'.tmp');temp.write_bytes((stage/n).read_bytes());temp.replace(D/n)
 print('Published policy snapshot verified; all eight catalogs restored.')
