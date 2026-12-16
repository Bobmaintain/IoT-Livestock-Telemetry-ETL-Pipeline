import argparse,logging

from .config import Settings
from .pipeline import run_pipeline
from .database import load_to_database

def main():
    p = argparse.ArgumentParser(description='Run livestock telemetry ETL'); 
    p.add_argument('--load-db', action='store_true') 
    
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    
    s=Settings.from_env() 
    result=run_pipeline(s)
    
    if a.load_db: 
        print(f"Loaded {load_to_database(result['data'],s.database_url)} curated rows.")
        
    print('ETL metrics:') 
    [print(f'  {k}: {v}') for k,v in result['metrics'].items()]
    
if __name__=='__main__': 
    main()
    
