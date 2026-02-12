from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    file_path = Column(String)
    status = Column(String, default="uploaded") # uploaded, processing, clean, leaky
    leakage_score = Column(Float, nullable=True)
    metadata_json = Column(JSON, nullable=True) # Store stats, columns, etc.
    uploader_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    uploader = relationship("User")

class LeakageLog(Base):
    __tablename__ = "leakage_logs"
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"))
    check_type = Column(String) # Correlation, Temporal, Proxy, Anomaly
    severity = Column(String) # Low, Medium, High, Critical
    message = Column(String)
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    dataset = relationship("Dataset")

class ModelPerformance(Base):
    __tablename__ = "model_performance"
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"))
    accuracy = Column(Float)
    f1_score = Column(Float)
    auc_roc = Column(Float)
    artifacts_path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    dataset = relationship("Dataset")
