from collections import defaultdict
from typing import Any


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def analyze_events(events, long_duration_threshold=0.020):
 
    if not _number(long_duration_threshold) or long_duration_threshold < 0:
        raise ValueError("long_duration_threshold must be a non-negative number")

    if not isinstance(events, list):
        raise TypeError("events must be a list of dictionaries")

    normalized = []
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise TypeError(f"event at index {index} must be a dictionary")
        if not _number(event.get("timestamp")):
            raise ValueError(f"event at index {index} needs a numeric timestamp")
        if event.get("event") not in {
            "task_start", "task_end", "wait_start", "wait_end", "sample"
        }:
            raise ValueError(f"event at index {index} has an unsupported event type")
        item = dict(event)
        item.setdefault("task_id", "unknown")
        item.setdefault("thread_id", "unknown")
        item.setdefault("task_name", str(item["task_id"]))
        normalized.append(item)

    normalized.sort(key=lambda item: item["timestamp"])

    # A separate open-span map lets nested tasks be tracked independently.
    open_spans = {}
    task_records = []
    wait_records = []
    samples_by_task = defaultdict(int)
    samples_by_thread = defaultdict(int)
    warnings = []

    for item in normalized:
        kind = item["event"]
        task_id = str(item["task_id"])
        thread_id = str(item["thread_id"])
        key = (task_id, thread_id)

        if kind in ("task_start", "wait_start"):
            if key in open_spans:
                warnings.append({
                    "kind": "unmatched_or_nested_start",
                    "task_id": task_id,
                    "thread_id": thread_id,
                    "timestamp": item["timestamp"],
                    "message": f"New {kind} arrived before the previous span closed."
                })
            open_spans[(kind, key)] = item
        elif kind in ("task_end", "wait_end"):
            start_kind = "task_start" if kind == "task_end" else "wait_start"
            start = open_spans.pop((start_kind, key), None)
            if start is None:
                warnings.append({
                    "kind": "unmatched_end",
                    "task_id": task_id,
                    "thread_id": thread_id,
                    "timestamp": item["timestamp"],
                    "message": f"{kind} has no matching {start_kind}."
                })
                continue

            duration = item["timestamp"] - start["timestamp"]
            if duration < 0:
                warnings.append({
                    "kind": "invalid_duration",
                    "task_id": task_id,
                    "thread_id": thread_id,
                    "message": "End timestamp occurred before start timestamp."
                })
                continue

            record = {
                "task_id": task_id,
                "thread_id": thread_id,
                "task_name": start.get("task_name", task_id),
                "start_timestamp": start["timestamp"],
                "end_timestamp": item["timestamp"],
                "duration_seconds": round(duration, 6),
            }
            if start_kind == "task_start":
                task_records.append(record)
                if duration > long_duration_threshold:
                    warnings.append({
                        "kind": "long_task",
                        "task_id": task_id,
                        "thread_id": thread_id,
                        "duration_seconds": round(duration, 6),
                        "threshold_seconds": long_duration_threshold,
                        "message": "Measured task duration exceeded the configured threshold; this is an indicator, not a confirmed cause."
                    })
            else:
                wait_records.append(record)

        elif kind == "sample":
            samples_by_task[task_id] += 1
            samples_by_thread[thread_id] += 1

    # Report spans that were opened but never closed.
    for (start_kind, (task_id, thread_id)), start in open_spans.items():
        warnings.append({
            "kind": "unclosed_span",
            "task_id": task_id,
            "thread_id": thread_id,
            "start_timestamp": start["timestamp"],
            "message": f"{start_kind} has no matching end event."
        })

    task_summary = {}
    for record in task_records:
        key = record["task_id"]
        task_summary.setdefault(key, {
            "task_id": key,
            "task_name": record["task_name"],
            "execution_count": 0,
            "total_execution_seconds": 0.0,
            "max_execution_seconds": 0.0,
        })
        summary = task_summary[key]
        duration = record["duration_seconds"]
        summary["execution_count"] += 1
        summary["total_execution_seconds"] += duration
        summary["max_execution_seconds"] = max(summary["max_execution_seconds"], duration)

    for summary in task_summary.values():
        count = summary["execution_count"]
        summary["total_execution_seconds"] = round(summary["total_execution_seconds"], 6)
        summary["average_execution_seconds"] = round(
            summary["total_execution_seconds"] / count, 6
        )
        summary["max_execution_seconds"] = round(summary["max_execution_seconds"], 6)

    thread_summary = {}
    for record in task_records + wait_records:
        key = record["thread_id"]
        thread_summary.setdefault(key, {
            "thread_id": key,
            "completed_task_count": 0,
            "total_task_execution_seconds": 0.0,
            "completed_wait_count": 0,
            "total_wait_seconds": 0.0,
            "sample_count": samples_by_thread[key],
        })
        summary = thread_summary[key]
        if record in task_records:
            summary["completed_task_count"] += 1
            summary["total_task_execution_seconds"] += record["duration_seconds"]
        else:
            summary["completed_wait_count"] += 1
            summary["total_wait_seconds"] += record["duration_seconds"]

    for summary in thread_summary.values():
        summary["total_task_execution_seconds"] = round(
            summary["total_task_execution_seconds"], 6
        )
        summary["total_wait_seconds"] = round(summary["total_wait_seconds"], 6)

    return {
        "schema_version": "1.0",
        "threshold_seconds": long_duration_threshold,
        "totals": {
            "input_event_count": len(events),
            "completed_task_count": len(task_records),
            "completed_wait_count": len(wait_records),
            "sample_event_count": sum(samples_by_task.values()),
            "warning_count": len(warnings),
        },
        "tasks": list(task_summary.values()),
        "threads": list(thread_summary.values()),
        "task_executions": task_records,
        "wait_intervals": wait_records,
        "samples_by_task": dict(samples_by_task),
        "warnings": warnings,
        "interpretation": {
            "measured_facts": [
                "Durations are calculated from matched start/end timestamps.",
                "Sample counts are counts of received sample events."
            ],
            "heuristic_warnings": [
                "long_task means duration exceeded the configured threshold; it does not prove the task caused a performance problem."
            ]
        }
    }
    
def main():
    
    import json
    
    with open("inputs/events.json","r") as file:
        events=json.load(file)
        
    result=analyze_events(events)
    
    print(json.dumps(result,indent=4))
    
    with open("output/performance_report.json","w") as file:
        json.dump(result, file, indent=4)
        

        
if __name__=="__main__":
    main();
    
