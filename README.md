# StickerSpace

A full-stack sticker-collection game built with Django and MySQL. Users can play games at different difficulty levels, collect stickers, and track their progress through a persistent collection system.

## Features

- **User Authentication** – User registration, login, and account management.
- **Sticker Collections** – Collect stickers across three rarity tiers: Common, Rare, and Epic.
- **Multiple Difficulty Levels** – Play games on Easy, Normal, or Hard difficulty.
- **Game Logic** – Track scores and game outcomes, including wins and losses.
- **Persistent Data** – Store user information, collections, and game progress in a MySQL database.
- **Administrative Controls** – Restrict certain management operations to superusers.
- **Automated Testing** – Use Selenium to automate and test critical user workflows.

## Tech Stack

- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** Selenium

## Getting Started

### Prerequisites

- Python
- MySQL Server
- Git

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/MihajloSicovic/StickerSpace.git
   cd StickerSpace
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   On Windows:

   ```bash
   venv\Scripts\activate
   ```

   On macOS/Linux:

   ```bash
   source venv/bin/activate
   ```

3. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root, using `.env.example` as a template. Fill in the required environment variables, including your database connection settings.

   **Do not commit your `.env` file**, as it may contain sensitive configuration details.

5. Create and populate the MySQL database by executing the SQL script provided in the repository. Make sure the database name and credentials match the values configured in your `.env` file.

6. Start the Django development server:

   ```bash
   python manage.py runserver
   ```

   The application will be available at `http://127.0.0.1:8000/`.

## Running Tests

Run the Django test suite with:

```bash
python manage.py test
```

Selenium tests can be used to automate important user workflows and verify application behavior through the browser.

## Project Description

StickerSpace is a web-based game centered around collecting virtual stickers. It combines user authentication, interactive game mechanics, and database-backed collection management. Players can challenge themselves at different difficulty levels, earn stickers, and build collections across multiple rarity tiers.
