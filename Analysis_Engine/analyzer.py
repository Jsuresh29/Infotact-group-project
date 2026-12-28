from Analysis_Engine.duration import (
    calculate_duration,
    convert_to_milliseconds,
    convert_to_seconds
)

# Sample task timestamps

start_time=1_000_000_000
end_time=3_000_000_000

# calculate execution duration

duration=calculate_duration(start_time,end_time)

#convert duration

milliseconds=convert_to_milliseconds(duration)
seconds=convert_to_seconds(duration)

#display results

print('Tachyonpulse Analysis Engine')
print('-'*10)

print("Start Time:",start_time)
print("End Time:", end_time)

print("Duration(ns)",duration)
print("Duration(ms)",milliseconds)
print("Duration(sec)",seconds)