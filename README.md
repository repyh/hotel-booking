# Hotel Booking Application – CLI

This document explains how to set up and run the hotel booking application based on a command-line interface (CLI).

## Prerequisites
- Python 3.11 or newer installed on your system
- Access to PowerShell terminal on Windows

## Preparation Steps (Optional but Recommended)
1. Open PowerShell and navigate to the project directory.
2. Upgrade `pip` to the latest version:
   ```powershell
   python -m pip install --upgrade pip
   ```
   The CLI application only uses Python's standard library, no additional packages need to be installed.


## Running the Program (CLI)
1. Make sure you are in the project directory or the virtual environment is active (if created).
2. Run the following command:
   ```powershell
   python -m src.main
   ```
3. Follow the on-screen instructions to search for rooms, make bookings, record payments, and display reports from the terminal.

## Running the GUI App
1. Make sure you are in the project directory or the virtual environment is active (if created).
2. Ensure you have the required package for the calendar widget:
   ```powershell
   pip install tkcalendar
   ```
3. Run the following command to launch the graphical interface:
   ```powershell
   python -m src.ui.app
   ```
4. The hotel booking application window will open. Use the interface to search for rooms, make bookings, and manage hotel data.

## Running Unit Tests (Optional)
To verify core functionality, run:
```powershell
python -m unittest discover -s tests -v
```

## Main Directory Structure
- `src/` – application source code, including models, services, utilities, and CLI entry point (`src/main.py`).
- `tests/` – collection of unit tests.

This project was made as a final project for OOP course.
