from pathlib import Path
import numpy as np
import pandas as pd

def create_messy_agtech_data(num_rows=250, output_path = 'data/raw/raw_iot_collars.csv'):
    rng = np.random.default_rng(42) 
    ts = pd.Timestamp.now(tz='UTC').floor('s') - pd.to_timedelta(rng.integers(1,86400,num_rows),unit='s')
    df=pd.DataFrame({
        'animal_id': rng.choice([1001,1002,1003,1004,1005,None],num_rows),
        'log_timestamp': ts.astype(str),
        'rumination_time_mins': rng.integers(15,45,num_rows),
        'step_count': rng.integers(100,800,num_rows),
        'body_temp_c':np.round(rng.normal(38.8,.4,num_rows),2)})
    
    if num_rows>=3: 
        df.loc[0,'body_temp_c']=99.9; 
        df.loc[1,'body_temp_c']=0.0; 
        df.loc[2,'log_timestamp']='not-a-timestamp'
    p = Path(output_path) 
    p.parent.mkdir(parents=True, exist_ok=True) 
    df.to_csv(p, index=False) 
    print(f'Generated {len(df)} synthetic records at {p}') 
    return p

if __name__=='__main__': 
    create_messy_agtech_data()
