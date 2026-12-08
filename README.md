@"
# 📊 Smart Galla — AI Digital Hisab Assistant

**Smart Galla** is an easy-to-use digital ledger made for local shopkeepers. Instead of writing in paper notebooks or learning complex accounting software, a shopkeeper can simply speak or type their daily sales and expenses in everyday Hinglish, and the app organizes everything automatically.

## ✨ What It Does
- **🎙️ Speak or Type Entries:** Say or type things like *"Ramesh ko 5kg chawal 300 ka udhaar diya"*, and the app automatically saves the customer name, item, quantity, amount, and payment type (`Cash`, `UPI`, or `Udhaar`).
- **🤖 Ask Questions in Plain Language:** Type questions like *"Kis customer par sabse zyada udhaar baaki hai?"* or *"Aaj total kitni sale hui?"* and get instant answers directly from your database.
- **📈 Live Business Summary:** Shows real-time totals for **Cash Collection**, **UPI Collection**, **Pending Udhaar**, and **Net In-Hand Cash**, along with interactive visual charts.

## 🛠️ Tech Stack
- **Frontend:** Streamlit, Custom CSS
- **Voice & AI:** Groq Whisper (`whisper-large-v3`), Google Gemini 2.5 Flash
- **Database & Analytics:** SQLite, Pandas, Plotly

## 🚀 How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/saranshAgarwal041/Smart-Galla.git](https://github.com/saranshAgarwal041/Smart-Galla.git)
   cd Smart-Galla
