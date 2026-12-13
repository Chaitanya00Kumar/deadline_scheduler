# Installation Guide

Welcome to Slate! Follow the instructions below to set up and run Slate on your machine.

## Prerequisites

Before getting started, make sure you have:

- Python installed (Python 3.14.2 was used during development).
- Git installed.
- An internet connection.
- A Groq API key for AI-powered task decomposition.

## 1. Clone the Repository

Open your terminal and run:

```bash
git clone https://github.com/Chaitanya00Kumar/deadline_scheduler.git
cd deadline_scheduler
```

## 2. Create a Virtual Environment

A virtual environment keeps Slate's dependencies separate from other Python projects.

Run:

```bash
python -m venv .venv
```

If `python` doesn't work, try `python3` on macOS/Linux or `py` on Windows.

### Activate the Virtual Environment

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Once activated, your terminal should indicate that the virtual environment is active.

## 3. Install Dependencies

With the virtual environment activated, install all required packages:

```bash
python -m pip install -r requirements.txt
```

This installs all the Python packages required to run Slate.

## 4. Set Up Your Groq API Key

Slate uses Groq's API for AI-powered task decomposition.

You will need a Groq API key to use this functionality.

### Getting an API Key

1. Visit [Groq Console](https://console.groq.com/).
2. Sign in or create an account.
3. Navigate to the [API Keys page](https://console.groq.com/keys).
4. Create a new API key.
5. Copy and securely save the generated key.

**Important:** Treat your API key like a password. Never share it or upload it to GitHub.

For more information, refer to the [official Groq Quickstart Guide](https://console.groq.com/docs/quickstart).

### Creating the `.env` File

In the root directory of the Slate repository (the same directory as the main Python file), create a new file named:

```text
.env
```

Add the following line:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace `your_groq_api_key_here` with the API key you generated.

Save the file.

**Note:** Make sure the file is named exactly `.env`, not `.env.txt`.

## 5. Run Slate

Make sure your virtual environment is activated and run:

```bash
python main.py
```

Replace `main.py` with the actual application entry-point filename if it differs.

You're all set!

---

## Troubleshooting

**1. Python command not recognised**

Make sure Python is installed and added to your system PATH. Try `python3` or `py` depending on your operating system.

**2. Dependencies are missing**

Make sure your virtual environment is activated and run:

```bash
python -m pip install -r requirements.txt
```

**3. Groq API key not detected**

- Check that your `.env` file is in the repository's root directory.
- Make sure the variable is named `GROQ_API_KEY`.
- Check that your API key was copied correctly.

**4. PowerShell refuses to activate the virtual environment**

If PowerShell blocks the activation script, you can use Command Prompt instead, or consult the Python documentation for virtual-environment activation options.

---

## Additional Notes

- Keep your `.env` file private. It should never be committed to the repository.
- The `.env` file and other local configuration files are not included in the repository.
- You can deactivate your virtual environment at any time by running:

```bash
deactivate
```
