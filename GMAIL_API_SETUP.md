# Gmail API Setup Guide

This guide will walk you through setting up Gmail API access for the Outing Form Automation System.

## Prerequisites

- A Google account (your Woxsen email: sainishant.gajanandbiradar_2028@woxsen.edu.in)
- Python installed with required packages (already done)

## Step-by-Step Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console. cloud.google.com/)
2. Sign in with your Google account
3. Click on the project dropdown at the top (next to "Google Cloud")
4. Click "NEW PROJECT"
5. Enter project details:
   - **Project name**: `Outing Form Automation` (or any name you prefer)
   - **Organization**: Leave as "No organization"
6. Click "CREATE"
7. Wait for the project to be created (you'll see a notification)

### Step 2: Enable Gmail API

1. Make sure your new project is selected (check the project dropdown at the top)
2. In the left sidebar, click on "APIs & Services" → "Library"
   - Or use the search bar and type "API Library"
3. In the API Library search box, type "Gmail API"
4. Click on "Gmail API" from the results
5. Click the blue "ENABLE" button
6. Wait for the API to be enabled (takes a few seconds)

### Step 3: Configure OAuth Consent Screen

1. In the left sidebar, go to "APIs & Services" → "OAuth consent screen"
2. Select **External** as the User Type
3. Click "CREATE"
4. Fill in the required fields on **App information** page:
   - **App name**: `Outing Form Automation`
   - **User support email**: Select your email from dropdown
   - **Developer contact information**: Enter your email: `sainishant.gajanandbiradar_2028@woxsen.edu.in`
5. Click "SAVE AND CONTINUE"

6. On the **Scopes** page (if you see it):
   - **Option A - If you see "ADD OR REMOVE SCOPES" button:**
     - Click "ADD OR REMOVE SCOPES"
     - In the filter box, type "gmail.readonly"
     - Check the box for `https://www.googleapis.com/auth/gmail.readonly`
     - Click "UPDATE"
   - **Option B - If you don't see the scopes page or button:**
     - Just click "SAVE AND CONTINUE" to skip this page
     - The scope will be automatically requested when you first run the program
   - Click "SAVE AND CONTINUE"

7. On the **Test users** page:
   - Click "ADD USERS"
   - Enter your email: `sainishant.gajanandbiradar_2028@woxsen.edu.in`
   - Click "ADD"
   - Click "SAVE AND CONTINUE"

8. Review the summary and click "BACK TO DASHBOARD"

**Note:** Don't worry if you couldn't add the scope manually. The application code already specifies the required scope (`gmail.readonly`), and Google will automatically request it during the first authentication.

### Step 4: Create OAuth 2.0 Credentials

1. In the left sidebar, go to "APIs & Services" → "Credentials"
2. Click "CREATE CREDENTIALS" at the top
3. Select "OAuth client ID"
4. If prompted to configure consent screen, you've already done this in Step 3
5. Configure the OAuth client:
   - **Application type**: Select "Desktop app"
   - **Name**: `Outing Automation Desktop Client`
6. Click "CREATE"
7. A dialog will appear with your credentials - click "DOWNLOAD JSON"
8. Save the downloaded file

### Step 5: Set Up Credentials File

1. The downloaded file will have a name like `client_secret_XXXXX.json`
2. **Rename** this file to exactly: `credentials.json`
3. **Move** the `credentials.json` file to your project folder:
   ```
   C:\Users\saini\PROJECT\outing\credentials.json
   ```
4. Verify the file is in the correct location (same folder as `main.py`)

### Step 6: First-Time Authentication

When you run the program for the first time:

1. Run the program:
   ```bash
   python main.py
   ```

2. A browser window will automatically open asking you to sign in
3. Sign in with your Woxsen email: `sainishant.gajanandbiradar_2028@woxsen.edu.in`
4. You'll see a warning "Google hasn't verified this app"
   - Click "Advanced"
   - Click "Go to Outing Form Automation (unsafe)"
   - This is safe because it's your own app
5. Review the permissions:
   - The app is requesting to "Read your email messages and settings"
   - Click "Allow"
6. You'll see "The authentication flow has completed"
7. Close the browser window
8. A `token.json` file will be created in your project folder
9. The program will continue running automatically

### Step 7: Verify Setup

After authentication, the program should:
- ✓ Load your configuration
- ✓ Authenticate with Gmail
- ✓ Search for outing form emails
- ✓ Continue with the automation

## Important Files

After setup, you should have these files in your project folder:

```
outing/
├── credentials.json    (OAuth client credentials - DO NOT SHARE)
├── token.json         (Access token - created after first auth)
├── config.py          (Your student info - already configured)
└── main.py           (Main program)
```

## Security Notes

⚠️ **NEVER share or commit these files to version control:**
- `credentials.json` - Contains your OAuth client secret
- `token.json` - Contains your access token
- `config.py` - Contains your personal information

These files are already listed in `.gitignore` to prevent accidental commits.

## Troubleshooting

### "credentials.json not found"
- Make sure you renamed the downloaded file to exactly `credentials.json`
- Verify it's in the same folder as `main.py`

### "Access blocked: This app's request is invalid"
- Make sure you added yourself as a test user in Step 3
- Verify the OAuth consent screen is configured correctly

### "The authentication flow has completed" but program doesn't continue
- This is normal - close the browser and check your terminal
- The program should continue automatically

### Token expired or invalid
- Delete `token.json`
- Run the program again to re-authenticate

## Gmail API Scope Explanation

The app uses this scope:
- `https://www.googleapis.com/auth/gmail.readonly`

This scope allows the app to:
- ✓ Read your email messages
- ✓ Search for emails with specific keywords
- ✗ Cannot send emails
- ✗ Cannot delete emails
- ✗ Cannot modify emails

This is the minimum permission needed for the automation to work safely.

## Next Steps

Once setup is complete:
1. Forward the outing form email to your Woxsen email
2. Run `python main.py`
3. The automation will handle everything else!

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the error messages in the terminal
3. Verify all files are in the correct location
4. Make sure you're using your Woxsen email for authentication
