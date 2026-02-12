from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import shutil
from engine.leakage_detector import LeakageDetectionEngine
from engine.trainer import ModelTrainer
import database, models, dependencies

app = FastAPI(title="Data Leakage Detection API", version="0.1.0")

# Folders for data storage
UPLOAD_DIR = "data/raw"
CLEAN_DIR = "data/clean"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CLEAN_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Data Leakage Detection & Prevention System API is running"}

@app.post("/token")
async def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    import auth
    
    # Find user
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Verify password
    if not auth.verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid password")
    
    # Create access token
    from datetime import timedelta
    access_token = auth.create_access_token(
        data={"sub": user.username, "is_admin": user.is_admin},
        expires_delta=timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/audit/upload")
async def upload_dataset(
    file: UploadFile = File(...), 
    # target: str = "target",
    # datetime_col: str = None,
    target: str = Form("auto"),
    datetime_col: str = Form(None),
    db: Session = Depends(database.get_db),
    # current_user = Depends(dependencies.get_current_user) # Uncomment for production
):
    # 1. Receipt & Storage
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 2. Register in DB
    db_dataset = models.Dataset(
        filename=file.filename,
        file_path=file_path,
        status="uploaded"
    )
    db.add(db_dataset)
    db.commit()
    db.refresh(db_dataset)
    
    # 3. Trigger Audit
    try:
        engine = LeakageDetectionEngine(file_path, target_column=target, datetime_column=datetime_col)
        audit_results = engine.run_full_audit()
        # Add metadata about which column was chosen as target
        audit_results["target_column"] = engine.target
    except ValueError as e:
        db_dataset.status = "error"
        db.commit()
        raise HTTPException(status_code=400, detail=str(e))
    
    # 4. Handle Results (Flowchart logic)
    if audit_results["status"] == "Leaky":
        db_dataset.status = "leaky"
        # Log to Alerts
        for issue in audit_results["leakages"]:
            log = models.LeakageLog(
                dataset_id=db_dataset.id,
                check_type=issue["type"],
                severity=issue["severity"],
                message=issue["message"]
            )
            db.add(log)
        db.commit()
        return {
            "status": "blocked",
            "message": "Leakage detected! Dataset blocked from further processing.",
            "results": audit_results
        }
    else:
        # Move to clean storage
        clean_path = os.path.join(CLEAN_DIR, file.filename)
        shutil.move(file_path, clean_path)
        db_dataset.file_path = clean_path
        db_dataset.status = "training"
        db.commit()

        # 5. Train Model (Auto-detect classification vs regression)
        import numpy as np
        import pandas as pd
        temp_df = pd.read_csv(clean_path)
        m_type = "regression" if temp_df[engine.target].dtype == np.float64 else "classification"
        
        trainer = ModelTrainer(clean_path, target_column=engine.target, model_type=m_type)
        train_results = trainer.train()

        # 6. Save Performance
        perf = models.ModelPerformance(
            dataset_id=db_dataset.id,
            accuracy=train_results["metrics"].get("accuracy", 0),
            f1_score=train_results["metrics"].get("f1_score", 0),
            artifacts_path=train_results["artifact_path"]
        )
        db_dataset.status = "completed"
        db.add(perf)
        db.commit()

        return {
            "status": "completed",
            "message": "Audit passed. Model trained and stored.",
            "results": audit_results,
            "metrics": train_results["metrics"],
            "model_type": m_type,
            "target_column": engine.target
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
