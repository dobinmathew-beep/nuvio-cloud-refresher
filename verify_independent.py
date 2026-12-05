#!/usr/bin/env python3
# Backdrop verification independently compares every centre panel with the live IndianRegional catalog head.
# Full mode checks all four outputs together; producer workflow_run checks are scoped to the completed publisher.
import csv,datetime as dt,gzip,hashlib,io,json,os,re,subprocess,sys,tempfile,time,urllib.parse,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo
R=Path(__file__).resolve().parent; O=R/"verification"; O.mkdir(exist_ok=True)
T=dt.datetime.now(ZoneInfo("Asia/Muscat")).isoformat(); U="NuvioIndependentVerifier/1.0"
A=os.getenv("ADDON_BASE_URL","https://the-great-indian-addon.vercel.app").rstrip("/")
E="https://dobin-india-epg-feed.quickfield138.chatgpt.site"; B="https://dobin-nuvio-live-backdrops.quickfield138.chatgpt.site"; H="https://dobin-nuvio-star-cards.quickfield138.chatgpt.site"; S="https://83e20802dcf1-indian-streams.baby-beamup.club"
def get(url,timeout=120):
 q=urllib.request.Request(url+("&" if "?" in url else "?")+"verify="+str(time.time_ns()),headers={"User-Agent":U,"Cache-Control":"no-cache"})
 with urllib.request.urlopen(q,timeout=timeout) as x:return x.status,dict(x.headers.items()),x.read()
def js(url):return json.loads(get(url)[2])

RAW_CATALOG_BASE="https://raw.githubusercontent.com/dobinmathew-beep/nuvio-cloud-refresher/"

def catalog_order_date(item,kind):
 # The publisher normalizes catalogSortDate/releaseDate to the effective
 # date: later of theatrical and digital for movies, latest digital/episode
 # for series. Prefer that canonical value over stale raw provider dates.
 value=item.get("catalogSortDate") or item.get("releaseDate")
 if not value:
  if kind=="series":
   value=item.get("latestEpisodeReleasedAt") or item.get("ottDate")
  else:
   value=item.get("ottDate") or item.get("releaseDate")
 return str(value or "")[:10]

def catalog_order_key(item,kind,today=None):
 today=today or dt.datetime.now(ZoneInfo("Asia/Muscat")).date().isoformat()
 day=catalog_order_date(item,kind)
 if kind=="series":
  phase=1
 else:
  availability=item.get("availability") or []
  theatrical_dates=[
   entry.get("date") for entry in availability
   if isinstance(entry,dict) and entry.get("kind")=="theatrical"
  ]
  theatrical_dates.extend(
   entry.get("date") for entry in item.get("theatricalReleases",[])
   if isinstance(entry,dict))
  theatrical_dates.extend([item.get("theatricalReleaseDate")])
  if item.get("hasTheatricalRelease"):
   theatrical_dates.append(item.get("originalReleaseDate"))
  if item.get("releaseKind")=="theatrical":
   theatrical_dates.append(item.get("releaseDate"))
  theatrical=any(re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(x or "")[:10]) for x in theatrical_dates)
  digital_dates=[
   entry.get("date") for entry in availability
   if isinstance(entry,dict) and entry.get("kind")=="digital"
  ]
  digital_dates.extend([item.get("ottDate"),item.get("digitalReleaseDate"),item.get("ottReleaseDate")])
  digital=[str(x)[:10] for x in digital_dates if re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(x or "")[:10])]
  if not digital and item.get("releaseKind")=="digital" and re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(item.get("releaseDate") or "")[:10]):
   digital=[str(item.get("releaseDate"))[:10]]
  first_digital=min(digital) if digital else ""
  if theatrical: phase=3
  elif first_digital and first_digital>today: phase=2
  elif first_digital: phase=1
  else:
   physical=any(isinstance(entry,dict) and entry.get("kind")=="physical" and entry.get("date")
                for entry in availability) or bool(item.get("physicalReleases"))
   phase=0 if physical or day else -1
 return (phase,bool(day),day,str(item.get("name") or "").casefold())

def validate_catalog_order(public_rows,source_rows,kind,catalog_id):
 actual=[str(x.get("id","")) for x in public_rows]
 assert len(actual)==len(source_rows),f"{catalog_id} count mismatch: expected {len(source_rows)}, got {len(actual)}"
 expected_rows=sorted(source_rows,key=lambda item:catalog_order_key(item,kind),reverse=True)
 expected=[str(x.get("id","")) for x in expected_rows]
 source_ids=[str(x.get("id","")) for x in source_rows]
 if source_ids!=expected:
  mismatch=next(i for i,(a,e) in enumerate(zip(source_ids,expected)) if a!=e)
  raise AssertionError(f"{catalog_id} canonical snapshot is not phase-aware newest-to-oldest at index {mismatch}: expected {expected[mismatch]}, got {source_ids[mismatch]}")
 if actual!=expected:
  mismatch=next(i for i,(a,e) in enumerate(zip(actual,expected)) if a!=e)
  raise AssertionError(f"{catalog_id} public order differs from canonical phase-aware order at index {mismatch}: expected {expected[mismatch]}, got {actual[mismatch]}")
 dates=[catalog_order_date(item,kind) for item in expected_rows]
 missing=[i for i,value in enumerate(dates) if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",value)]
 assert not missing,f"{catalog_id} has missing/invalid canonical sort dates at indexes {missing[:8]}"
 return {"entries":len(actual),"order":"canonical-phase-aware-order-match","newest":dates[0] if dates else None,"oldest":dates[-1] if dates else None}
def addon():
 c=[]
 def check(label,fn):
  try:c.append({"name":label,"status":"pass","details":fn()})
  except Exception as e:c.append({"name":label,"status":"fail","error":str(e)[:700]})
 def manifest():
  m=js(A+"/manifest.json");assert m.get("name")=="The Great Indian Addon",m.get("name")
  assert len(m.get("catalogs",[]))==8,"expected eight catalogs"
  return {"name":m["name"],"catalogs":len(m["catalogs"])}
 check("public manifest",manifest)
 def cats():
  m=js(A+"/manifest.json")
  data_health=js(A+"/data-health.json")
  source_commit=str(data_health.get("sourceCommit") or "")
  assert re.fullmatch(r"[a-f0-9]{40}",source_commit),"public data-health did not identify its catalog source commit"
  source_url=RAW_CATALOG_BASE+source_commit+"/dobins-indian-catalog/data/catalogs.json"
  source_catalogs=json.loads(get(source_url,120)[2])
  assert isinstance(source_catalogs,dict),"invalid canonical catalog snapshot"
  counts={};order_checks={};order_errors=[]
  for x in m["catalogs"]:
   i,t=x.get("id"),x.get("type");assert i and t in ("movie","series"),str(x)
   source_rows=source_catalogs.get(i)
   assert isinstance(source_rows,list) and source_rows,"missing canonical source catalog "+str(i)
   rows=[];skip=0
   while True:
    route=A+"/install/ff/catalog/"+t+"/"+urllib.parse.quote(i,safe="")
    if skip:route+="/skip="+str(skip)
    page=js(route+".json").get("metas")
    assert isinstance(page,list),"invalid catalog page "+i
    assert len(page)<=50,"catalog page exceeds configured size: "+i
    rows.extend(page)
    if len(page)<50:break
    skip+=len(page)
    assert skip<=len(source_rows)+50,"catalog pagination did not terminate: "+i
   counts[i]=len(rows)
   try:order_checks[i]=validate_catalog_order(rows,source_rows,t,i)
   except Exception as e:
    order_checks[i]={"status":"fail","error":str(e)[:500]}
    order_errors.append({"catalog":i,"error":str(e)[:500]})
  assert len(counts)==8
  assert not order_errors,"catalog release-order verification failed: "+json.dumps(order_errors,ensure_ascii=False)
  return {"catalogs":8,"entries":counts,"source_commit":source_commit,"order_checks":order_checks}
 check("all eight public catalog endpoints",cats)
 def health():
  h=js(A+"/health.json");v=h.get("checkout",{})
  assert isinstance(v.get("ready"),bool),"missing checkout readiness"
  if v.get("configured"):assert v["ready"]
  return {"checkout":v}
 check("public health endpoint",health)
 return {"status":"pass" if all(x["status"]=="pass" for x in c) else "fail","checked_at":T,"public_url":A,"checks":c}
def epg():
 c=[]
 try:
  s=js(E+"/status.json")
  for k in ("revision","checked_utc","matched_ids","playlist_channel_ids","unresolved_ids","programmes"):assert k in s,"missing "+k
  assert int(s["matched_ids"])>0 and int(s["programmes"])>0
  assert int(s["matched_ids"])+int(s["unresolved_ids"])==int(s["playlist_channel_ids"])
  when=dt.datetime.fromisoformat(s["checked_utc"].replace("Z","+00:00"));age=dt.datetime.now(dt.timezone.utc)-when.astimezone(dt.timezone.utc)
  assert dt.timedelta(hours=-1)<=age<=dt.timedelta(hours=36),"stale EPG "+str(age)
  c.append({"name":"public status and freshness","status":"pass","details":{k:s[k] for k in ("revision","checked_utc","matched_ids","playlist_channel_ids","unresolved_ids","programmes")}})
 except Exception as e:return {"status":"fail","checked_at":T,"public_url":E,"checks":[{"name":"status","status":"fail","error":str(e)[:700]}]}
 try:
  gz=get(E+"/India_EPG.xml.gz")[2];root=ET.fromstring(gzip.decompress(gz));assert root.tag=="tv"
  ch=root.findall("channel");pr=root.findall("programme");ids={x.get("id") for x in ch}
  assert len(ids)==len(ch)==int(s["matched_ids"]);assert len(pr)==int(s["programmes"])
  assert all(x.get("channel") in ids and x.findtext("title","").strip() for x in pr)
  c.append({"name":"published XMLTV","status":"pass","details":{"bytes":len(gz),"channels":len(ch),"programmes":len(pr)}})
 except Exception as e:c.append({"name":"published XMLTV","status":"fail","error":str(e)[:700]})
 for n in ("Channel_Matching_Report.csv","Unresolved_Channels.csv","Source_Crosscheck_Report.csv","Validation_Summary.json","Source_Health_Report.json"):
  try:
   b=get(E+"/"+urllib.parse.quote(n))[2]
   if n.endswith(".csv"):d={"rows":len(list(csv.DictReader(io.StringIO(b.decode("utf-8-sig")))))}
   else:d={"keys":list(json.loads(b))[:10]}
   assert next(iter(d.values())),"empty report"
   c.append({"name":n,"status":"pass","details":d})
  except Exception as e:c.append({"name":n,"status":"fail","error":str(e)[:500]})
 return {"status":"pass" if all(x["status"]=="pass" for x in c) else "fail","checked_at":T,"public_url":E,"checks":c}
CATALOGS={"hindi":"hi","tamil":"ta","malayalam":"ml","telugu":"te"}
MOVIE_CENTRE_STYLES="wall cascade spotlight filmstrip gallery ribbon duo polaroid neon towers".split()
COMBINED_CENTRE_STYLES=MOVIE_CENTRE_STYLES+"mosaic fan orbit triptych cinema steps cross shelf widescreen diamond".split()

def first_catalog_movie(metas):
 # Deliberately independent from featured.py: use the first real, poster-backed
 # IMDb- or TMDB-linked movie in raw source order. Reels and backdrops share
 # this same ID eligibility and first-title ordering policy.
 for movie in metas:
  mid=str(movie.get("id","")).split("||",1)[0]
  name=str(movie.get("name",""))
  if (re.fullmatch(r"tt\d+|tmdb:\d+",mid)
      and movie.get("type")=="movie" and bool(movie.get("poster"))
      and not re.search(r"OTT\s*Releases|Hindi\s*Dubbed|promo|unlock|promotional",name,re.I)):
   return {"id":mid,"name":name}
 raise AssertionError("No poster-backed IMDb- or TMDB-linked movie in the current catalog")

def validate_reel_metadata(metadata, expected):
 # Public MP4 integrity alone is not enough: the published reel must open
 # with the first eligible movie in the current raw IndianRegional catalog.
 movies=metadata.get("movies",[]) if isinstance(metadata,dict) else []
 ids=[str(x.get("id","")).split("||",1)[0] for x in movies if isinstance(x,dict)]
 first=ids[0] if ids else ""
 expected_id=str(expected.get("id","")).split("||",1)[0]
 assert len(ids)==20,f"expected 20 reel movies, found {len(ids)}"
 assert first==expected_id,f"stale reel opening: expected {expected_id} ({expected.get('name')}), got {first}"
 assert str(metadata.get("opening_movie_id","")).split("||",1)[0]==first,"opening_movie_id does not match the first rendered movie"
 assert metadata.get("opening_selection")=="catalog-order","reel opening is not marked as catalog-order"
 assert metadata.get("selection_policy")=="catalog-order-v3","unexpected reel selection policy"
 assert metadata.get("opening_version")==1,"unexpected reel opening version"
 return {"opening_movie_id":first,"opening_movie_name":movies[0].get("name"),"expected_catalog_head_id":expected_id,"expected_catalog_head_name":expected.get("name"),"film_count":len(ids)}

def backdrops():
 try:
  p=subprocess.run([sys.executable,str(R/"verify_backdrops.py")],cwd=R,capture_output=True,text=True,timeout=1200)
  z=[x[8:] for x in p.stdout.splitlines() if x.startswith("SUMMARY ")]
  assert z,(p.stderr or p.stdout)[-1200:]
  s=json.loads(z[-1])
  base_errors=s.get("errors",[])
  base_ok=(p.returncode==0 and s.get("statuses")==160 and s.get("images")==16 and not base_errors)

  # Always perform this second pass, even when verify_backdrops.py reports a
  # mismatch. Otherwise a failed legacy check would short-circuit the genuinely
  # independent raw-catalog comparison below.
  heads={}
  for lang,cat in CATALOGS.items():
   catalog=js(f"{S}/catalog/movie/{cat}.json")
   heads[lang]=first_catalog_movie(catalog.get("metas",[]))
  tasks=[]
  for lang,head in heads.items():
   for kind,styles in (("movies",MOVIE_CENTRE_STYLES),("combined",COMBINED_CENTRE_STYLES)):
    for style in styles:tasks.append((lang,kind,style,head))
  def check_centre(task):
   lang,kind,style,head=task
   try:
    d=js(f"{B}/status/{lang}/{kind}/{style}.json?check=1")
    centre=d.get("centerMovie",{})
    actual=str(centre.get("id","")).split("||",1)[0]
    assert (actual==head["id"] and centre.get("selection")=="catalog-order"
            and centre.get("catalogRank")==0 and d.get("renderVersion")=="catalog-head-v2"), json.dumps({
             "layout":f"{lang}/{kind}/{style}","expected":head,"actual":actual,
             "selection":centre.get("selection"),"catalogRank":centre.get("catalogRank"),
             "renderVersion":d.get("renderVersion")},ensure_ascii=False)
    return {"layout":f"{lang}/{kind}/{style}","status":"pass"}
   except Exception as e:
    return {"layout":f"{lang}/{kind}/{style}","status":"fail","error":str(e)[:900]}
  with __import__("concurrent.futures").futures.ThreadPoolExecutor(max_workers=4) as pool:
   centre_results=list(pool.map(check_centre,tasks))
  centre_failures=[x for x in centre_results if x["status"]!="pass"]
  ok=base_ok and not centre_failures and len(centre_results)==120
  return {"status":"pass" if ok else "fail","checked_at":T,"public_url":B,
          "details":s,"base_verification_returncode":p.returncode,
          "base_errors":base_errors,"raw_catalog_heads":heads,
          "centre_layouts_checked":len(centre_results),
          "centre_failures":centre_failures,
          "method":"160 public layout/status checks, 16 JPEG checks, plus an unconditional independent raw-catalog first-movie comparison across all 120 movie and combined centre layouts"}
 except Exception as e:return {"status":"fail","checked_at":T,"public_url":B,"error":str(e)[:2200]}

def reels():
 m=json.loads((R/"state/media.json").read_text());out=[]
 for lang,cat in CATALOGS.items():
  key="/hero/"+lang+".mp4"
  try:
   # Re-read the raw catalogue independently of the reel producer and compare
   # its first eligible movie with the public daily metadata for this reel.
   catalog=js(f"{S}/catalog/movie/{cat}.json")
   expected=first_catalog_movie(catalog.get("metas",[]))
   metadata=js(H+"/hero/"+lang+"-daily.json")
   opening=validate_reel_metadata(metadata,expected)
   item=m[key];data=get(H+key,240)[2];digest=hashlib.sha256(data).hexdigest()
   assert b"ftyp" in data[:32] and len(data)>100000,"not a valid MP4 payload"
   assert digest==item["sha256"] and len(data)==int(item["bytes"]),"public bytes/hash differ from media manifest"
   with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
    f.write(data);f.flush()
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,sample_rate,channels","-of","json",f.name],capture_output=True,text=True,timeout=90)
    assert p.returncode==0,p.stderr[-500:];v=json.loads(p.stdout);ss=v.get("streams",[])
    assert any(x.get("codec_type")=="video" for x in ss) and any(x.get("codec_type")=="audio" for x in ss),"audio/video stream missing"
    duration=float(v["format"]["duration"]);assert 45<=duration<=55,"duration "+str(duration)
    p=subprocess.run(["ffmpeg","-v","error","-i",f.name,"-f","null","-"],capture_output=True,text=True,timeout=240)
    assert p.returncode==0,p.stderr[-700:]
   out.append({"language":lang,"status":"pass","bytes":len(data),"sha256":digest,"duration_seconds":round(duration,3),"streams":ss,**opening})
  except Exception as e:out.append({"language":lang,"status":"fail","error":str(e)[:900]})
 return {"status":"pass" if all(x["status"]=="pass" for x in out) else "fail","checked_at":T,"public_url":H,"reels":out,"method":"raw-catalog first-title comparison, public daily metadata, MP4 hash/size, ffprobe and full ffmpeg decode"}
def verification_summary(outputs, selected):
 names=("addon","epg","backdrops","reels")
 scope=list(selected) or list(names)
 overall_passed=sum(outputs.get(n,{}).get("status")=="pass" for n in names)
 scope_passed=sum(outputs.get(n,{}).get("status")=="pass" for n in scope)
 overall_ok=overall_passed==len(names)
 scope_ok=scope_passed==len(scope)
 return {
  "summary":{"passed":overall_passed,"total":len(names),"status":"pass" if overall_ok else "fail"},
  "scope":{"outputs":scope,"passed":scope_passed,"total":len(scope),"status":"pass" if scope_ok else "fail"}
 }


def main():
 prior={}
 try:prior=json.loads((O/"latest.json").read_text())
 except Exception:pass
 outputs=prior.get("outputs",{})
 for n in ("addon","epg","backdrops","reels"):
  outputs.setdefault(n,{"status":"not_run","checked_at":None,"note":"Awaiting first independent check"})
 selected=[x.strip() for x in os.getenv("VERIFY_ONLY","").split(",") if x.strip()]
 if not selected:selected=["addon","epg","backdrops","reels"]
 funcs={"addon":addon,"epg":epg,"backdrops":backdrops,"reels":reels}
 for n in selected:
  if n not in funcs:raise SystemExit("Unknown VERIFY_ONLY target: "+n)
  try:outputs[n]=funcs[n]()
  except Exception as e:outputs[n]={"status":"fail","checked_at":T,"error":str(e)[:1200]}
 r={"schema_version":1,"checked_at":T,"timezone":"Asia/Muscat","verification_mode":"independent-public-output","outputs":outputs}
 r.update(verification_summary(outputs,selected))
 overall_passed=r["summary"]["passed"]
 scope_passed=r["scope"]["passed"]
 scope_status=r["scope"]["status"]
 (O/"latest.json").write_text(json.dumps(r,indent=2)+"\n")
 lines=["# Independent Nuvio output verification","",f"**Checked:** {T} (Oman time)",f"**Overall stored outputs:** {overall_passed}/4 passed",f"**This run's scope:** {', '.join(selected)} — {scope_passed}/{len(selected)} passed","","| Output | Result |","|---|---|"]
 for n in ("addon","epg","backdrops","reels"):lines.append(f"| {n.title()} | {r['outputs'][n].get('status','fail').upper()} |")
 for n in ("addon","epg","backdrops","reels"):
  x=r["outputs"][n];lines += ["",f"## {n.title()} — {x.get('status','fail').upper()}"]
  if "checks" in x:
   for y in x["checks"]:lines.append(f"- **{y['status'].upper()}** {y['name']}: {json.dumps(y.get('details',y.get('error','')),ensure_ascii=False)[:700]}")
  elif "reels" in x:
   for y in x["reels"]:lines.append(f"- **{y['status'].upper()}** {y['language']}: {json.dumps(y.get('error',y.get('duration_seconds')),ensure_ascii=False)[:700]}")
  else:lines.append(json.dumps(x.get("details",x.get("error")),indent=2)[:2400])
 (O/"latest.md").write_text("\n".join(lines)+"\n");print(json.dumps(r,indent=2),flush=True)
 if scope_status!="pass":raise SystemExit(1)
if __name__=="__main__":main()
