import unittest
from Analysis_Engine.aggregator import aggregate_events

class TestAggregator(unittest.TestCase):
    def setUp(self):
        self.events=[
            {
                "run_id":"run-001",
                "entity_id":"task-101",
                "entity_type":"task-start",
                "timestamp_ns":100   
            },
            {
                "run_id":"run-001",
                "entity_id":"task-102",
                "event_type":"task_start",
                "timestamp_ns":200
            },
            {
             "run_id":"run-001",
             "entity_id":"task-101",
             "event_type":"task_end",
             "timestamp_ns":500   
            },
            {
                "run_id":"run-001",
                "entity_id":"task-102",
                "event_type":"task_end",
                "timestamp_ns":800
            }
        ]
        
    def test_group_count(self):
        result=aggregate_events(self.events)
        self.assertEqual(len(result),2)
        
    def test_event_grouped_correctly(self):
        result=aggregate_events(self.events)
        
        task_101=next(
            group for group in result
            if group['entity_id']=='task-101'
        )
        
        self.assertEqual(len(task_101['events']),2)
        
    def test_timestamp_order(self):
        result=aggregate_events(self.events)
        
        for group in result:
            timestamps=[
                event['timestamp_ns']
                for event in group['events']
            ]
            
            self.assertEqual(timestamps,sorted(timestamps))
            
    def test_empty_events(Self):
        result=aggregate_events([])
        
        Self.assertEqual(result,[])
        
if __name__=='__main__':
    unittest.main()