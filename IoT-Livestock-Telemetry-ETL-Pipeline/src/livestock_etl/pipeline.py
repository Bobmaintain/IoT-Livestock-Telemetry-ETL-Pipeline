import logging
import pandas as pd
from .config import Settings

LOGGER = logging.getLogger('livestock_etl')
REQUIRED = ['animal_id','log_timestamp','rumination_time_mins','step_count','body_temp_c']

def run_pipeline(settings=None):
    s=settings or Settings.from_env() 
    s.output_dir.mkdir(parents=True, exist_ok=True); 
    s.quarantine_dir.mkdir(parents=True, exist_ok=True)
    
    if not s.input_path.exists(): 
        raise FileNotFoundError(f'Input CSV not found: {s.input_path}')
    
    raw = pd.read_csv(s.input_path) 
    missing = sorted(set(REQUIRED) - set(raw.columns))
    
    if missing: 
        raise ValueError(f'Missing required columns: {", ".join(missing)}')
    
    raw = raw.copy(); 
    raw.insert(0, 'source_row_number', range(2, len(raw)+2))
    raw['animal_id'] = pd.to_numeric(raw['animal_id'], errors='coerce'); 
    raw['log_timestamp'] = pd.to_datetime(raw['log_timestamp'], errors='coerce', utc=True)
    
    for c in ['rumination_time_mins', 'step_count', 'body_temp_c']: 
        raw[c] = pd.to_numeric(raw[c],errors='coerce')
        
    bad_id = raw.animal_id.isna()|(raw.animal_id%1!=0) 
    bad_ts = raw.log_timestamp.isna() 
    rejects = []
    
    for mask, reason in [(bad_id, 'missing_or_invalid_animal_id'), (~bad_id&bad_ts, 'missing_or_invalid_timestamp')]:
        if mask.any():
            x = raw.loc[mask].copy() 
            x['rejection_reason'] = reason 
            rejects.append(x)
            
    valid = raw.loc[~bad_id&~bad_ts].copy() 
    valid['animal_id'] = valid.animal_id.astype('int64')
    valid['body_temp_c_raw'] = valid.body_temp_c
    valid['temperature_anomaly'] = valid.body_temp_c.isna()|(valid.body_temp_c < s.temperature_min_c)|(valid.body_temp_c > s.temperature_max_c)
    valid.loc[valid.temperature_anomaly, 'body_temp_c'] = pd.NA
    
    dup = valid.duplicated(['animal_id', 'log_timestamp'], keep='first')
    
    if dup.any():
        x=valid.loc[dup].copy() 
        x['rejection_reason']='duplicate_animal_timestamp' 
        rejects.append(x)
        
    curated = valid.loc[~dup].copy()
    curated['activity_data_quality_flag'] = (curated.step_count.isna()|(curated.step_count < 0)|(curated.step_count%1 != 0)|curated.rumination_time_mins.isna()|(curated.rumination_time_mins < 0))
    curated = curated.sort_values(['log_timestamp', 'animal_id']).reset_index(drop=True)
    
    rejected = pd.concat(rejects, ignore_index=True) if rejects else pd.DataFrame()
    
    curated.to_csv(s.output_dir/'curated_livestock_telemetry.csv', index=False) 
    rejected.to_csv(s.quarantine_dir/'rejected_records.csv', index=False)
    
    metrics = {'input_records':len(raw), 
               'curated_records':len(curated), 
               'rejected_records':len(rejected), 
               'duplicate_records':int(dup.sum()), 
               'temperature_anomalies':int(curated.temperature_anomaly.sum()), 
               'activity_quality_flags':int(curated.activity_data_quality_flag.sum()),
               'valid_temperature_mean_c':round(float(curated.body_temp_c.mean()), 2) if curated.body_temp_c.notna().any() else None}
    
    pd.DataFrame([metrics]).to_csv(s.output_dir/'etl_run_metrics.csv', index=False) 
    LOGGER.info('ETL completed: %s', metrics)
    return {'data':curated, 'rejected':rejected, 'metrics':metrics}
