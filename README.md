# Minty — Telegram Bot for Border Monitoring, FX Rates & Visa Info

Minty is an all-in-one Python Telegram bot built with `pyTelegramBotAPI` to help travelers and drivers in Belarus track border queues, compare bank exchange rates, check weather, and access visa checklists and forms[cite: 3, 4].

## Key Features

* **Border Queue Tracking & Radar**
  * Queries the `belarusborder.by` JSON monitoring API for Checkpoint Brest (`ЗО «Брест»`) to show queue position, registration time, total cars, and estimated wait time
  * Runs background `threading` loops to monitor status changes, send milestone alerts, notify users when called to the checkpoint (`status == 3`), and support manual cancellation
  * Fetches checkpoint statistics and live camera snapshots for Belarus–EU crossings (`euroby.info`, `mon.declarant.by`) using `requests`, `BeautifulSoup`, and headless `Selenium`
* **Exchange Rates & FX Comparison**
  * Parses NBRB rates from `select.by` and compares USD/BYN, EUR/BYN, and EUR/USD buy/sell rates across banks in Minsk, Brest, and Hrodna (`bankibel.by`)
  * Highlights the best bank rates and supports expanding to the full bank ranking
* **Visa Documents & Forms**
  * Provides country-specific checklists and PDF/DOCX templates (Poland, Greece, Italy, Spain, Hungary, Germany) and consular booking links
* **Weather & Operations**
  * Scrapes current and next-day weather forecasts for major Belarusian cities from Rambler Weather
  * Includes a built-in support ticketing flow (`/support` and admin reply handlers), user tracking (`known_users.txt`), query logging (`car_data.txt`), and file logging (`example.log`)

## Tech Stack

* **Language:** Python 3
* **Bot Framework:** `pyTelegramBotAPI` (`telebot`)
* **Scraping & Automation:** `requests`, `BeautifulSoup4`, `lxml`, `Selenium` (headless Chrome)
* **Concurrency & Observability:** `threading`, standard `logging`[cite: 4]

## Project Structure

```text
.
├── main.py              # Bot handlers, scrapers, queue tracker, and polling loop
├── car_data.txt         # Logged vehicle queue lookups (generated at runtime)
├── known_users.txt      # Known Telegram user IDs (generated at runtime)
├── example.log          # Application log output (generated at runtime)
├── static/              # Bot assets (e.g., AnimatedSticker.tgs)
├── Visadocs/            # Visa document checklists
└── Visaforms/           # Visa application PDFs
```[cite: 4]
