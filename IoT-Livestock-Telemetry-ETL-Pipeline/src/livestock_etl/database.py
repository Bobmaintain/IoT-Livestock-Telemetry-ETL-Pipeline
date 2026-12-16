from pathlib import Path
from sqlalchemy import create_engine

def load_to_database(df, database_url, table_name = 'fact_livestock_telemetry'):
    if not table_name.replace('_','').isalnum(): 
        raise ValueError('Invalid table name')
    
    if database_url.startswith('sqlite:///'):
        import sqlite3
        p = Path(database_url[len('sqlite:///'):]) 
        p.parent.mkdir(parents=True, exist_ok=True)
        
        with sqlite3.connect(p) as conn: 
            df.to_sql(table_name, conn, if_exists='append', index=False)
        return len(df)
    
    engine = create_engine(database_url, pool_pre_ping=True)
    
    try: 
        df.to_sql(table_name,engine,if_exists='append',index=False,method='multi')
    finally: 
        engine.dispose()
    return len(df)
