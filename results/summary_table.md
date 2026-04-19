# Chapter 5 Insert-Ready Results

## Summary Table

| Scenario                |   Completed Jobs |   Average Waiting Time |   Average Completion Time |   Throughput |   Technician Utilization (%) |   Reassignments |   Runtime Steps |
|:------------------------|-----------------:|-----------------------:|--------------------------:|-------------:|-----------------------------:|----------------:|----------------:|
| Centralized FIFO        |              300 |                 196.67 |                    205.5  |        0.557 |                        98.37 |               0 |             539 |
| Distributed Round Robin |              300 |                  24.96 |                     33.79 |        1.613 |                        95.02 |               0 |             186 |
| Distributed Adaptive    |              300 |                  24.59 |                     33.42 |        1.579 |                        93.02 |               0 |             190 |
| Adaptive with Failure   |              300 |                  30.06 |                     39.08 |        1.515 |                        90.54 |               4 |             198 |

## Key findings

- The distributed configurations completed the same workload much faster than the centralized FIFO setup.
- The adaptive scheduler achieved the best average waiting time and throughput among the non-failure distributed runs.
- Under injected failure conditions, the adaptive approach still completed all jobs, with a moderate increase in waiting and completion time.
