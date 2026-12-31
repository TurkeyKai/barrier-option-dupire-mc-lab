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
PYTHONPATH=src python3 -m barrier_lab --lm-studio --report docs/sample_barrier_report.html
open docs/sample_barrier_report.html
```

---

## Step-by-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Verify Exact In-Out Parity (`price_barrier_closed_form`) (验证敲入-敲出平价恒等式)**  
   Owning one Down-and-Out Call plus one Down-and-In Call with the same strike and barrier replicates a Vanilla Call identically ($C_{\text{DO}} + C_{\text{DI}} = C_{\text{vanilla}}$).
2. **Step 2 — Eliminate Discrete-Monitoring Bias with Brownian Bridges (`price_barrier_mc_bridge`) (布朗桥连续敲出校正)**  
   Naive Monte Carlo only checks the barrier at discrete steps and misses intra-step breaches; the exact Brownian-bridge hitting probability fixes this bias.
3. **Step 3 — Quantify Barrier Knock-Out Discount & Pin Risk (量化敲出折价与障碍钉住风险)**  
   Compare the barrier option price against the vanilla call and inspect the continuous knock-out probability $P(\text{KO})$.
4. **Step 4 — Local LM Studio Exotics Hedging Brief (`--lm-studio`) (本地 LM Studio 奇异期权对冲简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for a barrier pin-risk and overhedging memo, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
