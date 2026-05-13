

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-666df2ec9e2e417aa2140aa4b2ff89ec-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg2NTI0MTEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUxZmYxLWYxMDEtN2UzMS1iM2JlLWY4NDRlOWRjZDg3YSJdfSwicnciOnsibnMiOlsiMDE5ZTFmZjEtZjEwMS03ZTMxLWIzYmUtZjg0NGU5ZGNkODdhIl19fSwicmlkIjoiMmVmYmIwOWItMDYwMS00MjY1LWI2ZmEtMDJiMGU1MGI4YWJiIn0.zLsutqpNSu8SkiU79RBSvaCVFRGPNEMZBvYKAs8NsVdhdJ3x6cWARcUccnE16I-3-Y4pdEMwMbk3UaKFSsFpCw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

