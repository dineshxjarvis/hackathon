"""
Database connection and utilities for AgriFlow
Supports PostgreSQL and SQLite for development
"""
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./agriflow.db"  # Default to SQLite for development
)

# SQLAlchemy engine
try:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    logger.info(f"Database connected: {DATABASE_URL}")
except Exception as e:
    logger.error(f"Database connection failed: {e}")
    raise

# Database dependency
def get_db():
    """Get database session for FastAPI dependency injection"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ORM Models are now defined in models.py

def migrate_sqlite():
    """Run lightweight schema migrations for SQLite database to add missing columns safely"""
    from sqlalchemy import text
    try:
        with engine.begin() as conn:
            # Check farmers table columns
            farmers_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(farmers)")).fetchall()}
            if farmers_cols:
                if "farmer_id" not in farmers_cols:
                    conn.execute(text("ALTER TABLE farmers ADD COLUMN farmer_id VARCHAR(50)"))
                    logger.info("Migrated: Added farmer_id column to farmers table")
                if "is_tenant_farmer" not in farmers_cols:
                    conn.execute(text("ALTER TABLE farmers ADD COLUMN is_tenant_farmer BOOLEAN DEFAULT 0"))
                    logger.info("Migrated: Added is_tenant_farmer column to farmers table")
                if "created_at" not in farmers_cols:
                    conn.execute(text("ALTER TABLE farmers ADD COLUMN created_at DATETIME"))
                    logger.info("Migrated: Added created_at column to farmers table")
                if "updated_at" not in farmers_cols:
                    conn.execute(text("ALTER TABLE farmers ADD COLUMN updated_at DATETIME"))
                    logger.info("Migrated: Added updated_at column to farmers table")
            
            # Check loans table columns
            loans_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(loans)")).fetchall()}
            if loans_cols:
                if "cooling_off_expires_at" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN cooling_off_expires_at DATETIME"))
                    logger.info("Migrated: Added cooling_off_expires_at column to loans table")
                if "is_cancelled" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN is_cancelled BOOLEAN DEFAULT 0"))
                    logger.info("Migrated: Added is_cancelled column to loans table")
                if "shap_explanations" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN shap_explanations JSON"))
                    logger.info("Migrated: Added shap_explanations column to loans table")
                if "kfs_pdf_path" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN kfs_pdf_path VARCHAR(255)"))
                    logger.info("Migrated: Added kfs_pdf_path column to loans table")
                if "created_at" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN created_at DATETIME"))
                    logger.info("Migrated: Added created_at column to loans table")
                if "updated_at" not in loans_cols:
                    conn.execute(text("ALTER TABLE loans ADD COLUMN updated_at DATETIME"))
                    logger.info("Migrated: Added updated_at column to loans table")
    except Exception as e:
        logger.warning(f"Lightweight SQLite migration skipped/failed: {e}")

# Create all tables
def init_db():
    """Initialize database tables"""
    try:
        # Import models here to ensure they are registered with Base before create_all
        import models
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        migrate_sqlite()
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise

if __name__ == "__main__":
    init_db()
