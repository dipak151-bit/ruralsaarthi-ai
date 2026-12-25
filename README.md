# ruralsaarthi-ai


An AI-powered rural business advisory and financial planning platform designed for rural entrepreneurs in India.

🔗 **Live Website:** https://ruralsaarthi.vercel.app/

## 📌 Problem Statement

Rural entrepreneurs often face difficulties understanding business opportunities, project costs, loan schemes, EMI payments, and financial planning.

## 💡 Our Solution

RuralSaarthi helps users explore business ideas, estimate financing needs, understand repayment schedules, and receive personalized business suggestions using Google Gemini AI.

## ✨ Features

- **Business Assessment** — Select from multiple rural business categories.
- **AI Business Suggestions** — Get business insights, opportunities, risks, and action plans.
- **Loan Calculator** — Estimate loan amounts, interest, quarterly instalments, and repayment schedules.
- **Monthly Money Plan** — Calculate expected revenue, expenses, and break-even sales.
- **Government Schemes** — Explore scheme information and application guidance.
- **Nearby Businesses** — Search for nearby businesses using map data.
- **Multilingual Interface** — English, Hindi, Marathi, and Gujarati.
- **Eligibility Guidance** — Understand basic scheme requirements.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| HTML | Website structure |
| CSS | Responsive design |
| JavaScript | Interactive calculations |
| Python | Backend logic |
| Flask | Web application and API |
| Gemini API | AI business recommendations |
| OpenStreetMap | Nearby business data |
| Vercel | Website deployment |
| GitHub | Source code hosting |

## 📂 Project Structure

```text
RuralSaarthi/
├── app.py
├── extras.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── static/
└── templates/
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/RuralSaarthi.git
cd RuralSaarthi
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure Gemini

Create a local `.env` file using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_gemini_api_key
```

Keep your actual API key private.

### 4. Start the application

```bash
python app.py
```

Open http://127.0.0.1:5000

## 🌐 Live Deployment

The project is hosted on Vercel.

https://ruralsaarthi.vercel.app/

Configure `GEMINI_API_KEY` in Vercel Environment Variables for AI recommendations.

## 📊 How It Works

1. Select a business category.
2. Enter village, district, state, and available capital.
3. Calculate the financing estimate.
4. Review the repayment schedule.
5. Read business recommendations and action plans.
6. Adjust the monthly money plan.

## 🎯 Example Businesses

- Dairy farming
- Kirana store
- Poultry farming
- Food processing
- Tailoring
- Mobile repair
- Flour mill
- Handicrafts
- Bakery

## ⚠️ Prototype Limitations

- Financial calculations are indicative estimates.
- AI recommendations require a working Gemini API connection.
- Sample analysis is shown when Gemini is unavailable.
- Local prices and market demand should be verified independently.
- Loan approval depends on the relevant lending institution.

## 👥 Team

**Team Name:** Nexora

**Project:** RuralSaarthi

**Category:** AI, Rural Development and Financial Planning

## 🎥 Hackathon Demo

The prototype demonstrates business assessment, financial planning, multilingual support, and AI recommendations for rural entrepreneurs.

