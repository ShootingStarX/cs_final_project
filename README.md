# cs_final_project

# 🍽️ NarxBot

## Smart Food Discovery Through Telegram

NarxBot is a Telegram-based food discovery platform designed to help users find restaurants and meals that match their budget and location.

The project aims to simplify the process of searching for food, comparing options, browsing menus, and planning visits through a familiar Telegram interface.

This repository contains the current MVP (Minimum Viable Product) version of the platform and demonstrates the core functionality of the system.

---

## Problem Statement

Finding suitable restaurants often requires users to browse multiple menus, compare prices manually, and spend time searching for options that fit their budget.

NarxBot addresses this challenge by providing:

- Location-based restaurant discovery
- Budget-oriented recommendations
- Menu browsing
- Reservation support
- Customer feedback collection

through a single Telegram bot.

---

## Current Functionality

### 🌐 Multi-Language Support

Users can interact with the bot in:

- Uzbek
- Russian

### 📍 Location-Based Search

Users may:

- Share their current location
- Select a district manually

The system then identifies nearby restaurants and cafes.

### 💰 Budget-Based Recommendations

Users can enter their preferred budget and receive food suggestions that fit their spending range.

### 🍔 Menu Browsing

Users can explore available menu items and restaurant offerings.

### 🪑 Reservation Workflow

The bot supports the reservation process by allowing users to select restaurants and reserve tables.

### ⭐ Ratings & Feedback

Customers can leave ratings and feedback after their experience.

### 🗄️ Database Integration

Application data is managed through SQLite for efficient storage and retrieval.

---

## Technology Stack

- Python
- Telegram Bot API
- SQLite
- AsyncIO
- AioSQLite

---

## Project Structure

```text
narx_bot/
│
├── data/
├── handlers/
├── utils/
│
├── bot.py
├── config.py
├── database.py
├── language.py
├── narx_bot.db
├── README.md
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

Before running the project, make sure you have:

- Python 3.10 or higher
- A Telegram Bot Token created through BotFather
- Required Python dependencies installed

### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/narxbot.git
cd narxbot
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Configuration

Open `config.py` and provide your own credentials:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_CHAT_ID = "YOUR_ADMIN_CHAT_ID"
```

You can create a Telegram bot and obtain a token using BotFather.

### Running the Application

```bash
python bot.py
```

The bot will start polling and become available through Telegram.

---

## Project Status

### Implemented

- Language selection
- User interaction flow
- Location processing
- District selection
- Budget filtering
- Restaurant discovery
- Menu browsing
- Reservation workflow
- Feedback collection
- SQLite database integration

### In Development

- Restaurant management tools
- Administrative dashboard
- Payment integration
- Advanced recommendation system
- Analytics and reporting

---

## Future Vision

NarxBot is intended to evolve into a complete restaurant discovery and reservation ecosystem that connects customers and restaurants through:

- Intelligent recommendations
- Reservation management
- Food ordering
- Customer insights
- Restaurant management tools

---

## Demo Data

This repository includes sample restaurant, menu, and reservation data for demonstration and testing purposes.

No production data or real customer information is included.

---

## Author

**Maftuna G'ulomova**

Developer and Founder of NarxBot

---

## Disclaimer

This project is currently under active development and represents the MVP stage of a larger food discovery and reservation platform.
