# HarvestIQ

## Project Overview

HarvestIQ is a data and analytics platform
developed for Ankit Bansal.

Phase 1 focuses on building a reliable data
foundation and market analytics platform using
historical agricultural transaction data and
public market price information.

## Technology Stack

- Python 3.11+
- DuckDB
- pandas
- Pandera
- PyArrow
- Parquet
- Streamlit
- pytest

## Environment Setup

Clone the repository: 

git clone  https://github.com/Prince-1302/HarvestIQ.git

Navigate to the project:      
   
 cd HarvestIQ

Create virtual environment: 

 python -m venv .venv

Activate on Windows:   

.venv\Scripts\Activate.ps1

Install dependencies:  

python -m pip install -r requirements.txt

## Verify Installation     

 python --version

python -c "import duckdb, pandas, pandera; print('Setup successful')"

## Project Objective

- Historical transaction data processing
- Data quality validation
- Agricultural market price comparison
- Business performance analytics
- Streamlit dashboard and reporting

## Data Confidentiality

Client transaction files and personal information
must not be committed to the Git repository.

## Project Phase

Phase 1 - Data Foundation and Market Analytics