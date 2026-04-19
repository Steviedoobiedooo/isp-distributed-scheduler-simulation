# Distributed ISP Provisioning and Dispatch Simulation

## 📌 Overview

This project implements a **simulation-based prototype** of a distributed system for ISP (Internet Service Provider) provisioning and technician dispatch operations.

The system models how service requests (e.g., installation, repair, upgrade) are processed using different scheduling strategies in both **centralized and distributed architectures**.

This simulation is developed as part of the **Master of Science in Information Technology (MSIT) Major in Systems Development** course requirement for **Computer Architecture and Operating Systems**.

---

## 🎯 Objectives

* Simulate ISP provisioning and dispatch workflows
* Compare **centralized vs distributed system performance**
* Implement and evaluate scheduling algorithms:

  * First-In-First-Out (FIFO)
  * Round Robin (RR)
  * Adaptive Dispatch Scheduler (proposed)
* Analyze system behavior under:

  * Normal workload
  * High workload
  * Failure conditions

---

## ⚙️ Features

* 📦 Job generation (installation, repair, upgrade, disconnection)
* 🧠 Multiple scheduling strategies
* 🌐 Distributed node simulation
* 👨‍🔧 Technician resource allocation
* ⚠️ Failure simulation (node + technician)
* 📊 Performance metrics:

  * Average waiting time
  * Average completion time
  * Throughput
  * Technician utilization
* 📈 Graph generation (optional)

---

## 🏗️ System Architecture (Conceptual)

```
[ Requests ]
     ↓
[ Job Queue ]
     ↓
[ Scheduler / Dispatcher ]
     ↓
[ Worker Nodes (Distributed) ]
     ↓
[ Technicians ]
     ↓
[ Completion / Retry ]
```

---

## 🧪 Simulation Scenarios

The system evaluates the following:

1. Centralized system using FIFO
2. Distributed system using Round Robin
3. Distributed system using Adaptive Scheduler
4. Distributed system with failure conditions
5. High workload stress scenario

---

## 🚀 How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Steviedoobiedooo/isp-distributed-scheduler-simulation.git
cd isp-distributed-scheduler-simulation
```

### 2. Run the simulation

```bash
python isp_simulation.py
```

---

## 📊 Sample Output

```
Scenario: Distributed Adaptive
Completed Jobs: 300
Average Waiting Time: 24.59
Average Completion Time: 33.42
Throughput: 1.579
Technician Utilization: 93.02%
```

---

## 📁 Project Structure

```
isp-distributed-scheduler-simulation/
├── isp_simulation.py
├── results/
│   ├── simulation_results.csv
|   ├── simulation_results.json
|   ├── summary_table.md
|   ├── sample_run_output
│   ├── graphs/
├── README.md
└── requirements.txt
```

---

## 📦 Requirements

Basic:

* Python 3.x

### Install dependencies

It is recommended to install dependencies using the provided `requirements.txt` file:

```bash
pip install -r requirements.txt
```

This will install all required libraries for running the simulation and generating graphs.
---

## 🧠 Key Contribution

This project introduces an **Adaptive Dispatch Scheduler** that:

* Dynamically assigns jobs based on node workload
* Considers technician availability
* Prioritizes urgent tasks
* Improves system efficiency under high load and failure scenarios

---

## 📚 Academic Context

This simulation supports the research paper:

**"Design and Performance Evaluation of a Cloud-Ready Distributed ISP Provisioning and Dispatch System"**

The implementation demonstrates the application of:

* Distributed Systems
* Operating System Scheduling
* Resource Allocation
* Fault Tolerance

---

## ⚠️ Disclaimer

This is a **simulation-based academic project**.
It is not intended to represent any specific ISP's internal system or production environment.

---

## 👨‍💻 Author

Steve Miayo
Master of Science in Information Technology (MSIT)

---

## 📌 License

This project is for academic purposes. You may modify and reuse with proper attribution.
