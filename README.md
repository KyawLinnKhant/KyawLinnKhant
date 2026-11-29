# Hi, I'm Kyaw Linn Khant

**Research Engineer, Embodied AI Systems Integration** at the Singapore Institute of Technology. I build robots that move, perceive and decide, from simulation to working hardware.

From implementing SLAM algorithms from scratch to training quadruped walking policies with sim-to-real transfer, I work across the full stack: state estimation, reinforcement learning, multi-agent systems, teleoperation and edge deployment.

**Portfolio:** [kyawlinnkhant.github.io/KyawLinnKhant](https://kyawlinnkhant.github.io/KyawLinnKhant/) (built from this repository)

---

## What I build

| Area | Projects |
|------|----------|
| **Reinforcement Learning** | Sim2Real quadruped (Isaac Lab → hardware), self-balancing robot (MuJoCo → TFLite MCU) |
| **Multi-Agent Systems** | MAPF with CBS + MARL (transformer communication, CBS-bootstrapped curriculum) |
| **Swarm Robotics** | Camera and lidar unknown-maze mapping, then cooperative tetromino transport (MuJoCo) |
| **Teleoperation** | Pico VR hand tracking driving BrainCo Revo 2 dexterous hands over ROS 2 |
| **Edge AI** | YOLO on Raspberry Pi, ONNX → TFLite int8 on Teensy 4.1 |
| **Autonomous Agents** | LangGraph SRE agent for self-healing Kubernetes clusters |

---

## Tech stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![C++](https://img.shields.io/badge/C++-00599C?style=flat-square&logo=cplusplus&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![ROS2](https://img.shields.io/badge/ROS_2-22314E?style=flat-square&logo=ros&logoColor=white)
![Isaac Lab](https://img.shields.io/badge/Isaac_Lab-76B900?style=flat-square&logo=nvidia&logoColor=white)
![MuJoCo](https://img.shields.io/badge/MuJoCo-FF6B35?style=flat-square)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=flat-square&logo=langchain&logoColor=white)

---

## Featured projects

### [MAPF-CBS + MARL](https://github.com/KyawLinnKhant/mapf-cbs)
Multi-agent path finding: optimal CBS baseline + MAPPO with transformer attention, CBS-bootstrapped curriculum, and lifelong goals. Pure Python, no ROS, runs natively on a Mac.

### [Sim2Real Quadruped](https://github.com/KyawLinnKhant/sim2real-quad)
12-joint walking robot trained in NVIDIA Isaac Lab via PPO, deployed on 3D-printed hardware through ROS 2 + Arduino. No hand-coded gaits.

### [Self-Balancing Robot RL](https://github.com/KyawLinnKhant/IMP_MJC_RL)
MuJoCo simulation → PPO → ONNX → TFLite int8 → Teensy 4.1. Full sim-to-real pipeline with 5-algorithm comparison.

### [TetraSwarm: Maze Mapping & Transport](https://github.com/KyawLinnKhant/TetraSwarm_Drones_MJC)
A drone swarm maps an unknown maze with camera + lidar fusion, then cooperatively carries Tetris payloads to the furthest reachable corner. Built with MuJoCo and Python.

### [Pico VR Hand Teleoperation for BrainCo Revo 2](https://kyawlinnkhant.github.io/KyawLinnKhant/project.html?id=pico-revo2)
WebXR hand tracking from a Pico 4 Ultra, streamed to a Jetson Thor, retargeted from 25 hand joints to the 6 values that drive a Revo 2 hand, with safety limits built in.

### [Chameleon-SRE](https://github.com/KyawLinnKhant/Chameleon_SRE)
Autonomous AI agent that monitors, diagnoses, and self-heals Kubernetes clusters using LangGraph + local LLM (Ollama). 100% local, zero cloud cost.

---

## Currently

Integrating robotic manipulation, perception, simulation and teleoperation into embodied AI demonstrators at SIT. On the side: Pico VR hand teleoperation for dexterous hands, and MAPF-CBS + MARL, where an optimal planner teaches RL agents to coordinate and then phases itself out.

---

[Portfolio](https://kyawlinnkhant.github.io/KyawLinnKhant/) | [LinkedIn](https://www.linkedin.com/in/kyawlinnkhant) | [Email](mailto:klkhant707@gmail.com)
