def aggregate_events(events):
    grouped_events={}
    
    for event in events:
        run_id=event['run_id']
        entity_id=event['entity_id']
        
        key=(run_id,entity_id)
        
        if key not in grouped_events:
            
            grouped_events[key]={
                "run_id":run_id,
                "entity_id":entity_id,
                "events":[]
            }
            
        grouped_events[key]["events"].append(event)
        
    # sort event in timesamps
    
    for group in grouped_events.values():
        
        group['events'].sort(
          key=lambda event : event['timestamp_ns']  
        )
    return list(grouped_events.values())