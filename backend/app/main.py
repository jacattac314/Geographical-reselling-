from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import auth, users, listings, bundles, ingest, messages

app = FastAPI(
    title="Geo-Resale Bundling API",
    description="Geo-aware resale bundling app: discover, group, and resell complementary local listings.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(listings.router, prefix="/listings", tags=["listings"])
app.include_router(bundles.router, prefix="/bundles", tags=["bundles"])
app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
app.include_router(messages.router, prefix="/messages", tags=["messages"])


@app.get("/health")
async def health():
    return {"status": "ok"}
