def calculate_duration(start_time,end_time):
    """calculate execution duration in nanoseconds"""
    
    if end_time < start_time:
        raise ValueError('End time could not be before start time')
    
    duration_ns=end_time - start_time
    
    return duration_ns

def convert_to_milliseconds(duration_ns):
    return duration_ns/1_000_000

def convert_to_seconds(duration_ns):
    return duration_ns/1_000_000_000

