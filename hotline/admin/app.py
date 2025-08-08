import os
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from bot.db import list_complaints, list_users, stats_counts  # важно: импорт из bot.db

app = FastAPI(title="Hotline Admin API")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "changeme")
auth_scheme = HTTPBearer()

def require_token(creds: HTTPAuthorizationCredentials = Depends(auth_scheme)):
    if creds.credentials != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")

class Complaint(BaseModel):
    ticket_no: str
    user_id: int
    username: str | None
    full_name: str | None
    category: str
    status: str
    created_at: str
    message_text: str | None
    file_type: str | None

@app.get("/api/stats", dependencies=[Depends(require_token)])
def api_stats():
    return stats_counts()

@app.get("/api/complaints", dependencies=[Depends(require_token)])
def api_complaints(category: str | None = Query(None), limit: int = 100, offset: int = 0):
    rows = list_complaints(category if category in ("complaint","suggestion") else None, limit=limit, offset=offset)
    out = []
    for r in rows:
        _id, ticket, uid, un, fn, cat, textval, ftype, status, created = r
        out.append(dict(ticket_no=ticket, user_id=uid, username=un, full_name=fn,
                        category=cat, status=status, created_at=str(created),
                        message_text=textval, file_type=ftype))
    return out

@app.get("/api/users", dependencies=[Depends(require_token)])
def api_users(limit: int = 100, offset: int = 0):
    rows = list_users(limit=limit, offset=offset)
    return [dict(user_id=uid, username=un, full_name=fn, last_activity=str(last), total_messages=total)
            for uid, un, fn, last, total in rows]
