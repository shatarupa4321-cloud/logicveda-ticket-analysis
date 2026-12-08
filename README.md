
# CivicPulse – Service Ticket Analytics

A data analytics project developed for Tarang Broadband
Private Limited (Simulated Client).

## Project Overview

CivicPulse focuses on analyzing customer service tickets,
identifying recurring faults, and evaluating service
resolution performance across different areas.

## Business Rules

- A ticket is considered a repeat when the same customer
  reports the same type of fault within 7 days.
- First-time resolution is reported by area and month.
- Customer waiting time is reported separately from
  resolution time.

## Technology Stack

- Python 3.11+
- Pandas
- NumPy
- Docker
- Git and GitHub

## Project Structure

```text
data/
  raw/
  processed/
notebooks/
src/
tests/
pipeline.py
requirements.txt
Dockerfile
README.md
```

## Setup Instructions

Clone the repository:

```bash
git clone https://github.com/shatarupa4321-cloud/logicveda-ticket-analysis.git
cd logicveda-ticket-analysis
```

Create a virtual environment:

```bash
py -3.11 -m venv .venv
```

Activate on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python pipeline.py
```

## Docker Setup

Build the Docker image:

```bash
docker build -t civicpulse .
```

Run the container:

```bash
docker run --rm civicpulse
```

## Project Status

Phase 1 – Data Foundation and Service Analytics.
