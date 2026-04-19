# Standalone ISP distributed scheduling simulation generated for the user's MSIT paper.
# This file contains the same simulator logic used to produce the attached results.


from dataclasses import dataclass, field
from typing import List, Optional, Dict
import random, statistics, json, csv, os

@dataclass
class Job:
    job_id: int
    arrival_time: int
    duration: int
    priority: int
    region: str
    job_type: str
    status: str = "waiting"
    assigned_time: Optional[int] = None
    completion_time: Optional[int] = None
    assigned_node: Optional[str] = None
    assigned_tech: Optional[str] = None

@dataclass
class Technician:
    tech_id: str
    region: str
    busy_until: int = 0
    active_time: int = 0
    jobs_completed: int = 0
    current_job: Optional[int] = None
    unavailable_windows: List[tuple] = field(default_factory=list)

    def is_available(self, t: int) -> bool:
        if self.current_job is not None and t < self.busy_until:
            return False
        return not any(start <= t < end for start, end in self.unavailable_windows)

@dataclass
class Node:
    node_id: str
    region: str
    technicians: List[Technician]
    failed_windows: List[tuple] = field(default_factory=list)

    def is_active(self, t: int) -> bool:
        return not any(start <= t < end for start, end in self.failed_windows)

    def current_load(self, t: int) -> int:
        return sum(1 for tech in self.technicians if not tech.is_available(t))

JOB_TYPES = ["installation", "repair", "upgrade", "disconnection"]
REGIONS = ["North", "Central", "South"]

def generate_jobs(n: int = 300, max_time: int = 120, seed: int = 42) -> List[Job]:
    rng = random.Random(seed)
    jobs = []
    for i in range(1, n + 1):
        job_type = rng.choices(JOB_TYPES, weights=[0.35, 0.35, 0.2, 0.1])[0]
        region = rng.choice(REGIONS)
        arrival = rng.randint(0, max_time)
        if job_type == "repair":
            duration = rng.randint(4, 10)
            priority = rng.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
        elif job_type == "installation":
            duration = rng.randint(8, 16)
            priority = rng.choices([1, 2, 3], weights=[0.2, 0.5, 0.3])[0]
        elif job_type == "upgrade":
            duration = rng.randint(5, 12)
            priority = rng.choices([1, 2, 3], weights=[0.2, 0.5, 0.3])[0]
        else:
            duration = rng.randint(3, 8)
            priority = rng.choices([1, 2, 3], weights=[0.1, 0.5, 0.4])[0]
        jobs.append(Job(i, arrival, duration, priority, region, job_type))
    jobs.sort(key=lambda j: (j.arrival_time, j.job_id))
    return jobs

def clone_jobs(jobs: List[Job]) -> List[Job]:
    return [Job(j.job_id, j.arrival_time, j.duration, j.priority, j.region, j.job_type) for j in jobs]

def create_nodes(num_nodes=3, techs_per_node=5, failure=False, tech_unavail=False) -> List[Node]:
    nodes = []
    for i, region in enumerate(REGIONS[:num_nodes], start=1):
        techs = []
        for t in range(1, techs_per_node + 1):
            unavailable_windows = [(55, 70)] if (tech_unavail and i == 2 and t == 1) else []
            techs.append(Technician(f"T{i}-{t}", region, unavailable_windows=unavailable_windows))
        failed_windows = [(60, 80)] if (failure and i == 2) else []
        nodes.append(Node(f"N{i}", region, techs, failed_windows=failed_windows))
    return nodes

def assign_fifo(queue, nodes, t):
    active_nodes = [n for n in nodes if n.is_active(t)]
    free = {n.node_id: [tech for tech in n.technicians if tech.is_available(t)] for n in active_nodes}
    assignments = []
    for job in list(queue):
        placed = False
        for node in active_nodes:
            if free[node.node_id]:
                tech = free[node.node_id].pop(0)
                assignments.append((job, node, tech))
                queue.remove(job)
                placed = True
                break
        if not placed:
            break
    return assignments

def assign_rr(queue, nodes, t, state):
    active_nodes = [n for n in nodes if n.is_active(t)]
    if not active_nodes:
        return []
    free = {n.node_id: [tech for tech in n.technicians if tech.is_available(t)] for n in active_nodes}
    rr_idx = state.setdefault("rr_idx", 0)
    assignments = []
    for job in list(queue):
        placed = False
        for offset in range(len(active_nodes)):
            node = active_nodes[(rr_idx + offset) % len(active_nodes)]
            if free[node.node_id]:
                tech = free[node.node_id].pop(0)
                assignments.append((job, node, tech))
                queue.remove(job)
                rr_idx = (rr_idx + offset + 1) % len(active_nodes)
                placed = True
                break
        if not placed:
            break
    state["rr_idx"] = rr_idx
    return assignments

def assign_adaptive(queue, nodes, t):
    active_nodes = [n for n in nodes if n.is_active(t)]
    if not active_nodes:
        return []
    free = {n.node_id: [tech for tech in n.technicians if tech.is_available(t)] for n in active_nodes}
    assignments = []
    queue.sort(key=lambda j: (j.priority, j.arrival_time, j.duration))
    for job in list(queue):
        candidates = []
        for node in active_nodes:
            available_techs = free[node.node_id]
            if available_techs:
                tech = min(available_techs, key=lambda x: x.busy_until)
                region_penalty = 0 if node.region == job.region else 1
                candidates.append((region_penalty, node.current_load(t), job.duration, tech.busy_until, node, tech))
        if candidates:
            _, _, _, _, node, tech = min(candidates, key=lambda x: (x[0], x[1], x[2], x[3], x[4].node_id))
            free[node.node_id].remove(tech)
            assignments.append((job, node, tech))
            queue.remove(job)
    return assignments

def run_simulation(jobs_base, mode="fifo", num_nodes=3, techs_per_node=5, failure=False, tech_unavail=False):
    jobs = clone_jobs(jobs_base)
    jobs_by_id = {j.job_id: j for j in jobs}
    nodes = create_nodes(num_nodes, techs_per_node, failure=failure, tech_unavail=tech_unavail)
    pending = list(jobs)
    queue = []
    completed = []
    timeline = []
    rr_state = {}
    reassignments = 0
    t = 0
    while len(completed) < len(jobs) and t < 5000:
        while pending and pending[0].arrival_time <= t:
            queue.append(pending.pop(0))
        for node in nodes:
            if not node.is_active(t):
                for tech in node.technicians:
                    if tech.current_job is not None:
                        job = jobs_by_id[tech.current_job]
                        if job.status == "assigned":
                            job.status = "waiting"
                            job.assigned_node = None
                            job.assigned_tech = None
                            queue.append(job)
                            reassignments += 1
                        tech.current_job = None
                        tech.busy_until = t
        for node in nodes:
            if not node.is_active(t):
                continue
            for tech in node.technicians:
                if tech.current_job is not None and t >= tech.busy_until:
                    job = jobs_by_id[tech.current_job]
                    job.status = "completed"
                    job.completion_time = t
                    tech.jobs_completed += 1
                    tech.current_job = None
                    completed.append(job)
        if mode == "fifo":
            assignments = assign_fifo(queue, nodes, t)
        elif mode == "rr":
            assignments = assign_rr(queue, nodes, t, rr_state)
        else:
            assignments = assign_adaptive(queue, nodes, t)
        for job, node, tech in assignments:
            job.status = "assigned"
            if job.assigned_time is None:
                job.assigned_time = t
            job.assigned_node = node.node_id
            job.assigned_tech = tech.tech_id
            tech.current_job = job.job_id
            tech.busy_until = t + job.duration
            tech.active_time += job.duration
        timeline.append({
            "time": t,
            "queue_length": len(queue),
            "completed_jobs": len(completed),
            "active_jobs": sum(1 for node in nodes for tech in node.technicians if tech.current_job is not None),
        })
        t += 1
    avg_wait = statistics.mean([(j.assigned_time - j.arrival_time) for j in jobs])
    avg_completion = statistics.mean([(j.completion_time - j.arrival_time) for j in jobs])
    throughput = len(completed) / t
    utilization = statistics.mean([tech.active_time / t for node in nodes for tech in node.technicians]) * 100
    return {
        "completed_jobs": len(completed),
        "avg_waiting_time": round(avg_wait, 2),
        "avg_completion_time": round(avg_completion, 2),
        "throughput": round(throughput, 3),
        "technician_utilization_pct": round(utilization, 2),
        "reassignments": reassignments,
        "runtime_steps": t,
        "timeline": timeline,
    }

if __name__ == "__main__":
    jobs = generate_jobs()
    scenarios = {
        "Centralized FIFO": run_simulation(jobs, "fifo", 1, 5),
        "Distributed Round Robin": run_simulation(jobs, "rr", 3, 5),
        "Distributed Adaptive": run_simulation(jobs, "adaptive", 3, 5),
        "Adaptive with Failure": run_simulation(jobs, "adaptive", 3, 5, failure=True, tech_unavail=True),
    }
    print(json.dumps(scenarios, indent=2))
