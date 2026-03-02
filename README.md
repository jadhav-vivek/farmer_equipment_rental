# AgriRent: Farmer Equipment Rental System 🚜

AgriRent is a modern, full-stack web application built to connect local farmers. It provides a platform where farmers can securely rent out their agricultural machinery or easily hire equipment from others in their community.

## 🌟 Key Features
- **Dual User Roles**: Seamlessly switch between renting equipment as a Customer or listing machinery as a verified Farmer.
- **Dynamic Pricing Tiers**: Automated calculation for daily, weekly, and monthly discount rates based on rental duration.
- **Internal Direct Messaging**: Built-in inbox for farmers and customers to communicate directly about pickup locations and order details.
- **Secure Authentication**: Encrypted user registration and login flows.
- **Integrated Checkout**: A streamlined checkout process capturing necessary farmer/customer details to finalize rentals immediately.
- **Modern UI/UX**: A responsive, glassmorphism-inspired design with keyframe animations, vibrant gradients, and intuitive layout.

## 🛠️ Technology Stack
- **Backend Framework**: Python 3 & [Flask](https://flask.palletsprojects.com/)
- **Database Architecture**: SQLite (`farmer.db`) & SQLAlchemy ORM
- **Security**: Flask-Bcrypt (Password Hashing)
- **Frontend**: HTML5 (Jinja2 Templating), Vanilla CSS3 (Custom Glass UI & Animations), Vanilla JS (Fetch API)
- **Icons**: FontAwesome 

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.8+ installed on your machine.

### 1. Install Dependencies
Install all required Python packages via pip:
```bash
pip install -r requirements.txt
```

### 2. Configure the Application
The application is pre-configured to use a local SQLite database, meaning no external database servers (like MySQL) are required to get started. The configuration automatically generates `farmer.db` in your `src` directory.

*(Note: If you plan to scale up to MySQL later, you can modify `src/config.py` appropriately as `pymysql` is already included in your dependencies).*

### 3. Run the Server
Launch the Flask development server by running:
```bash
# On Windows PowerShell
$env:PYTHONPATH="."; python src/main.py

# On Windows Command Prompt (CMD)
set PYTHONPATH=. && python src/main.py


### 4. Visit the Application
Once the server is running, open your web browser and navigate to:
```
http://127.0.0.1:5000/
```

## 📂 Project Structure
```text
farmer_equipment_rental/
├── requirements.txt      # Project dependencies
├── README.md             # Project documentation
└── src/
    ├── main.py           # Application entry point and Blueprint registration
    ├── config.py         # App configuration settings
    ├── farmer.db         # Auto-generated SQLite database
    ├── models/           # SQLAlchemy DB Models (User, Equipment, Order, Message)
    ├── routes/           # API and UI routing logic
    ├── static/           # CSS, custom assets, and image uploads
    └── templates/        # HTML Jinja2 Templates (Browse, Checkout, Dashboard, etc.)
```

