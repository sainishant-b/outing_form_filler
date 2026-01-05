# College Outing Form Automation

Automates the weekly college outing form submission process.

## Features

- Automatically calculates dates for next weekend (Friday departure, Sunday return)
- Updates PDF template with correct dates
- Fills and submits Microsoft Forms automatically
- Integrates with Gmail to find form links

## Quick Start

### First Time Setup

Run the setup wizard:

```bash
python setup.py
```

The wizard will guide you through:
1. Installing dependencies
2. Entering your student information
3. Configuring the Microsoft Forms URL
4. Setting up your PDF template
5. Configuring Gmail API
6. Logging into Microsoft account

### Running the Automation

After setup, run:

```bash
python form_filler_final.py
```

Or for full automation with Gmail integration:

```bash
python main.py
```

## Files

| File | Description |
|------|-------------|
| `setup.py` | Interactive setup wizard |
| `main.py` | Full automation orchestrator |
| `form_filler_final.py` | Form filling automation |
| `config.py` | Your configuration (auto-generated) |
| `date_calculator.py` | Date calculation logic |
| `pdf_editor.py` | PDF template editing |
| `gmail_handler.py` | Gmail API integration |
| `error_handler.py` | Logging utilities |

## Requirements

- Python 3.8+
- Brave or Chrome browser
- Gmail API credentials (for email integration)
- Microsoft account (for form submission)

## Manual Configuration

If you prefer manual setup, copy `config.example.py` to `config.py` and fill in your details.

## Troubleshooting

### Browser won't open
- Close all Brave/Chrome windows
- Delete `brave_automation_profile` folder
- Run again

### Form already submitted
- Microsoft Forms only allows one submission per account
- Contact form administrator to allow resubmission

### Gmail authentication fails
- Delete `token.json` and try again
- Verify `credentials.json` is valid

## License

MIT
