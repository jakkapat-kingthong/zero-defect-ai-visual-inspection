# ⚙️ Zero Defect AI: Industrial Visual Inspection System

![Python Version](https://img.shields.io/badge/python-3.12%2B-blue.svg)
![YOLOv11](https://img.shields.io/badge/model-YOLOv11-FF4B4B.svg)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)
![OpenCV](https://img.shields.io/badge/vision-OpenCV-5C3EE8.svg)
![Status](https://img.shields.io/badge/status-Production_Ready-success.svg)

An End-to-End, real-time computer vision and analytics solution designed to detect missing components (bolts) on manufacturing assembly lines. By combining Edge AI inference with an Enterprise-grade Monitoring Dashboard, this system ensures 100% quality control before products reach the customer.

---

## 📑 Table of Contents
- [About The Project](#-about-the-project)
- [System Architecture](#-system-architecture)
- [Key Features](#-key-features)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Technical Deep Dive](#-technical-deep-dive)
- [Future Roadmap](#-future-roadmap)
- [Contact](#-contact)

---

## 🚀 About The Project

In industrial manufacturing, manual quality inspection is prone to human error and fatigue. **Zero Defect AI** solves this by utilizing a custom-trained Object Detection model to continuously monitor parts on a conveyor belt or assembly station. 

###  System Demonstration
> **👉 [Watch the Full Video Demo Here](https://youtu.be/Jl7QU6Myojc)**

**(Optional: You can add a screenshot of your dashboard here)**
`![Dashboard Screenshot](logs/images/your_screenshot_name.jpg)`

---

## 🏗 System Architecture

The project is divided into two main micro-services running concurrently:
1. **Inference Engine (`bolt_camera.py`):** Captures video frames, runs YOLOv11 inference via Roboflow, applies temporal smoothing logic, and logs anomalies (CSV + Image Evidence).
2. **Control Room Dashboard (`dashboard.py`):** A Streamlit-based web application that actively monitors the CSV log, applies Data Engineering pipelines, and visualizes real-time KPIs and interactive charts.
[![Zero Defect AI Demo](demo_cover.jfif)]
---

## ✨ Key Features

*   **Real-time AI Inference:** Lightning-fast bolt detection optimized for local CPU/GPU environments.
*   **Temporal Smoothing Logic:** Implements a multi-frame validation system to eliminate false positives caused by motion blur or camera occlusion.
*   **Smart Event Logging:** Automatically captures and saves photographic evidence of defects without spamming duplicate logs for the same anomalous object.
*   **Enterprise Dark-Mode Dashboard:** Auto-refreshing UI built for factory control rooms, featuring KPI tracking, Severity Distribution (Donut Chart), and Defect Trends (Time-series with Moving Average).
*   **Base64 Image Rendering:** Securely renders local photographic evidence directly into the web interface.
*   **Data Collection Pipeline:** Includes `collect_data.py` to easily gather new edge-case images for continuous model retraining.

---

## 📂 Project Structure

```text
zero_defect_ai/
│
├── logs/                   # System generated logs
│   ├── defect_log.csv      # Database for all detected anomalies
│   └── images/             # Photographic evidence of defects
│
├── dataset/                # Raw images collected via collect_data.py
│
├── bolt_camera.py          # Core AI inference and detection script
├── dashboard.py            # Streamlit Analytics Dashboard
├── collect_data.py         # Utility script for dataset building
├── .gitignore              # Git ignore rules for clean repository
└── README.md               # Project documentation