# Exotic Barrier Option Pricer: Reiner-Rubinstein & Brownian Bridge MC (`barrier-option-dupire-mc-lab`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** exotic derivatives pricer implementing exact **Reiner-Rubinstein (1991)** closed-form continuous barrier options and **Brownian-Bridge Monte Carlo** intra-step hitting correction, verifying exact **In-Out Parity** ($C_{\text{DI}} + C_{\text{DO}} = C_{\text{vanilla}}$).  
> 零依赖纯 Python 奇异障碍期权定价实验室：实现精确 Reiner-Rubinstein 闭式解与布朗桥（Brownian Bridge）连续监控蒙特卡洛校正，并验证敲入-敲出平价恒等式。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/barrier-option-dupire-mc-lab.git
cd barrier-option-dupire-mc-lab
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m barrier_lab --report docs/sample_barrier_report.html
open docs/sample_barrier_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
