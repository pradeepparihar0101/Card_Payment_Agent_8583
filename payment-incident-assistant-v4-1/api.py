from fastapi import FastAPI,HTTPException
from sqlalchemy import select
from app.db import make_engine,init_db,get_session,Incident
from app.engine import summary,detect
app=FastAPI(title='Payment Incident Assistant V4.1 API')
e=make_engine();init_db(e)
@app.get('/health')
def health():return {'status':'ok'}
@app.get('/statistics')
def statistics():
 with get_session(e) as s:return summary(s)
@app.get('/incidents')
def incidents():
 with get_session(e) as s:return [dict(id=x.id,issuer=x.issuer,category=x.category,rate=x.rate,severity=x.severity) for x in s.scalars(select(Incident)).all()]
@app.post('/investigate')
def investigate():
 with get_session(e) as s:return {'new_incidents':detect(s)}
@app.get('/incidents/{id}')
def incident(id:int):
 with get_session(e) as s:
  x=s.get(Incident,id)
  if not x:raise HTTPException(404,'Incident not found')
  return dict(id=x.id,evidence=x.evidence,category=x.category,severity=x.severity)
