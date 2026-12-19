import json,urllib.request as u,urllib.parse as p
B="http://127.0.0.1:50021";log={}
def post(path,data=b""):
    return u.urlopen(u.Request(B+path,data=data,headers={"Content-Type":"application/json"}),timeout=120).read()
for k,t in json.load(open("voice/lines.json",encoding="utf-8")):
    q=json.loads(post("/audio_query?speaker=3&text="+p.quote(t)))
    q.update(speedScale=1.18,intonationScale=1.2,prePhonemeLength=.03,postPhonemeLength=.05,outputSamplingRate=44100)
    log[k]=q["kana"]; open(f"voice/{k}.wav","wb").write(post("/synthesis?speaker=3",json.dumps(q).encode()))
json.dump(log,open("voice/kana.json","w"),ensure_ascii=False,indent=1)
