import os,json,sqlite3,uuid,io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from pypdf import PdfReader
from .engine import run,POLICIES
app=FastAPI(title='DocFlow AI')
DB=os.getenv('DOCFLOW_DB','docflow-v2.db')
def connect():
    if os.getenv('DATABASE_URL'):
        import psycopg
        return psycopg.connect(os.environ['DATABASE_URL']), '%s'
    return sqlite3.connect(DB), '?'
def init():
    c,_=connect()
    with c: c.execute('CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
    c.close()
init()
def save(id,data):
    c,p=connect()
    with c: c.execute(f'INSERT INTO cases VALUES ({p},{p}) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload',(id,json.dumps(data)))
    c.close()
def load(id):
    c,p=connect(); row=c.execute(f'SELECT payload FROM cases WHERE id={p}',(id,)).fetchone(); c.close()
    if not row: raise HTTPException(404,'Case not found')
    return json.loads(row[0])
@app.post('/api/cases')
async def create(domain:str=Form(...),files:list[UploadFile]=File(...),mode:str=Form("local")):
    if mode not in ("local","openai") or (mode=="openai" and not os.getenv("OPENAI_API_KEY")): raise HTTPException(400,"Select local mode or configure OPENAI_API_KEY")
    if domain not in POLICIES or not 1<=len(files)<=10: raise HTTPException(400,'Invalid domain or file count')
    docs=[]
    for f in files:
        raw=await f.read(2_000_001)
        if len(raw)>2_000_000: raise HTTPException(413,'File exceeds 2 MB')
        try:
            if f.filename.lower().endswith('.pdf'):
                reader=PdfReader(io.BytesIO(raw)); text='\n'.join(p.extract_text() or '' for p in reader.pages[:30])
            elif f.filename.lower().endswith('.txt'): text=raw.decode('utf-8')
            else: raise ValueError('Unsupported file')
        except Exception: raise HTTPException(400,'Cannot read file: '+f.filename)
        if not text.strip(): raise HTTPException(400,'No extractable text; OCR not supported')
        docs.append({'name':f.filename,'text':text})
    from starlette.concurrency import run_in_threadpool
    try: result=await run_in_threadpool(run,domain,docs,mode)
    except Exception: raise HTTPException(502,'Processing failed. Check configuration or try local mode.')
    result.pop('documents',None); result['id']=str(uuid.uuid4()); save(result['id'],result); return result
@app.get('/api/cases')
def cases():
    c,_=connect(); rows=c.execute('SELECT payload FROM cases').fetchall(); c.close(); return [json.loads(r[0]) for r in rows]
class Review(BaseModel):
    decision:str
    note:str=''
@app.post('/api/cases/{id}/review')
def review(id:str,body:Review):
    data=load(id)
    if body.decision not in ('approved','changes_requested') or data['status']!='pending_review': raise HTTPException(409,'Invalid review transition')
    if body.decision=='approved' and data['issues']: raise HTTPException(409,'Resolve issues in a new case before approval')
    data.update(status=body.decision,review_note=body.note); save(id,data); return data
app.mount('/',StaticFiles(directory=Path(__file__).resolve().parents[1]/'frontend',html=True),name='frontend')
