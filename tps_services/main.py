from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import geometry, evaluation

app = FastAPI(
    title="Cloud-Native TPS Services (Phase A)",
    description="Isolated Phase A API endpoints for Geometry and Evaluation services.",
    version="1.0.0"
)

# Allow any client to test it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(geometry.router)
app.include_router(evaluation.router)

@app.get("/")
def root():
    return {"message": "Cloud-Native TPS Services API is online. Please visit /docs for the swagger interface."}
