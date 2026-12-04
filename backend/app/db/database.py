import urllib.parse
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import logging

logger = logging.getLogger("texlify.database")
logger.setLevel(logging.INFO)

# Force pymysql driver
database_url = settings.DATABASE_URL
if database_url.startswith("mysql://"):
    database_url = database_url.replace("mysql://", "mysql+pymysql://", 1)
if database_url.startswith("mysql+mysqldb://"):
    database_url = database_url.replace("mysql+mysqldb://", "mysql+pymysql://", 1)

# --- NEW: Safely handle and strip invalid URL query parameters ---
parsed_url = urllib.parse.urlparse(database_url)
query_params = urllib.parse.parse_qs(parsed_url.query)

connect_args = {}

# Check if an SSL mode was requested in the environment variable URL
if "ssl-mode" in query_params or "sslmode" in query_params:
    # PyMySQL enables SSL simply by passing an empty dict or specific certs to 'ssl'
    connect_args["ssl"] = {} 
    
    # Rebuild the URL without the problematic ssl parameters
    clean_query = {k: v for k, v in query_params.items() if k not in ["ssl-mode", "sslmode"]}
    new_query_string = urllib.parse.urlencode(clean_query, doseq=True)
    
    database_url = urllib.parse.urlunparse((
        parsed_url.scheme,
        parsed_url.netloc,
        parsed_url.path,
        parsed_url.params,
        new_query_string,
        parsed_url.fragment
    ))

# --- Create the Engine ---
engine = create_engine(
    database_url,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True,
    echo=False,
    connect_args=connect_args, # Pass the safe SSL configuration here
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database error: {e}")
        db.rollback()
        raise
    finally:
        db.close()