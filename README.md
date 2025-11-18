# Cost Analysis App

A simple Streamlit application for managing metal costing and component pricing.

## Features

- **Metals Master**: Manage metal types with deduction %, base rate, and density
- **Components**: Track components with their metal type, gross weight, margin, and other costs
- **Stock**: Monitor metal stock levels
- **Costing Summary**: View detailed costing analysis and metal utilization vs stock

## Installation

1. Clone the repository:
```bash
git clone https://github.com/rahulburman39-hash/Tubular-cost-analysis.git
cd Tubular-cost-analysis
```

2. Create a virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running Locally

```bash
streamlit run cost.py
```

The app will open at `http://localhost:8501`

## Deployment to Streamlit Cloud

1. Push your repository to GitHub
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Click "New app"
4. Select your repository, branch, and main file (`cost.py`)
5. Click "Deploy"

Your app will be live at `https://[your-username]-[repo-name].streamlit.app`

## Dependencies

- streamlit: Web framework
- pandas: Data manipulation and analysis

## License

MIT
