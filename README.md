# Plivo IVR System

A demo IVR (Interactive Voice Response) system built with Python/Flask and Plivo's voice API. This system demonstrates multi-level IVR menus with language selection, audio playback, and call forwarding capabilities.

## Features

- **Outbound Calling**: Initiate calls to any phone number via a simple web interface
- **Multi-level IVR Menu**:
  - **Level 1**: Language selection (English/Spanish)
  - **Level 2**: Action selection (Play audio message / Connect to associate)
- **Plivo XML Integration**: Uses Plivo's XML format for call flow control
- **Error Handling**: Gracefully handles invalid inputs and repeats menus when needed

## Project Structure

```
Project_1/
├── app.py                 # Main Flask application
├── plivo_ivr.py          # Plivo API client and IVR logic
├── templates/
│   └── index.html        # Web UI for triggering calls
├── static/
│   └── style.css         # Basic styling
├── .env                  # Environment variables (not in git)
├── .gitignore            # Exclude .env and other sensitive files
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Prerequisites

- Python 3.7 or higher
- Plivo account with:
  - Auth ID
  - Auth Token
  - Plivo phone number (for making outbound calls)
- Public URL for webhook callbacks (use ngrok for local development)

## Setup Instructions

### 1. Clone or Download the Repository

```bash
cd Project_1
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root with the following variables:

```env
PLIVO_AUTH_ID=your_auth_id_here
PLIVO_AUTH_TOKEN=your_auth_token_here
PLIVO_PHONE_NUMBER=your_plivo_number_here
ASSOCIATE_PHONE_NUMBER=associate_forwarding_number_here
AUDIO_FILE_URL=https://example.com/audio.mp3
BASE_URL=http://your-public-url.com
```

**Important**: The `.env` file is gitignored to prevent committing credentials. Never commit your Plivo credentials to version control.

### 5. Set Up Public URL for Webhooks

For local development, you'll need to expose your Flask app to the internet so Plivo can send webhook callbacks. Use one of these options:

#### Option A: Using ngrok (Recommended for Testing)

1. Install ngrok: https://ngrok.com/download
2. Start your Flask app (see Running the Application)
3. In a new terminal, run:
   ```bash
   ngrok http 5000
   ```
4. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
5. Update `BASE_URL` in your `.env` file with this URL

#### Option B: Deploy to a Cloud Service

Deploy your Flask app to services like:
- Heroku
- AWS
- Google Cloud Platform
- Any server with a public IP

## Running the Application

1. Make sure your virtual environment is activated
2. Start the Flask development server:

```bash
python app.py
```

The application will start on `http://localhost:5000`

3. Open your browser and navigate to `http://localhost:5000`
4. Enter a phone number and click "Make Call"

## How It Works

### Call Flow

1. **User initiates call** via web interface
2. **Flask app** makes outbound call using Plivo API
3. **Call is answered** → Plivo sends webhook to `/ivr-webhook?level=1`
4. **Level 1 Menu** (Language Selection):
   - System plays: "Welcome. Press 1 for English. Press 2 for Spanish."
   - User presses 1 or 2
   - Plivo sends webhook with digit to `/ivr-webhook`
5. **Level 2 Menu** (Action Selection):
   - System plays action menu in selected language
   - User presses 1 (play audio) or 2 (forward call)
   - Plivo sends webhook with digit to `/ivr-webhook`
6. **Action Execution**:
   - If 1: Plays audio file from configured URL
   - If 2: Forwards call to associate number

### IVR Menu Structure

**Level 1 - Language Selection:**
- Press 1 → English
- Press 2 → Spanish

**Level 2 - Action Selection:**
- Press 1 → Play audio message
- Press 2 → Connect to associate

## API Endpoints

### `GET /`
Serves the web interface for making calls.

### `POST /make-call`
Initiates an outbound call.

**Request Body:**
```json
{
  "phone_number": "+1234567890"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Call initiated successfully",
  "call_uuid": "abc-123-def-456",
  "status": "Calling..."
}
```

### `POST /ivr-webhook`
Handles Plivo webhook callbacks for IVR navigation. Returns Plivo XML responses.

**Query Parameters:**
- `level`: Current IVR level (1 or 2)
- `language`: Selected language ('en' or 'es')
- `Digits`: DTMF digit pressed by user

## Configuration

### Required Plivo Credentials

You need the following from your Plivo account:

1. **Auth ID**: Found in your Plivo dashboard
2. **Auth Token**: Found in your Plivo dashboard
3. **Plivo Phone Number**: A number you own in Plivo (used as caller ID)
4. **Associate Phone Number**: Number to forward calls to (can be any phone number)

### Audio File URL

The `AUDIO_FILE_URL` should point to a publicly accessible audio file. Supported formats:
- MP3
- WAV
- Other formats supported by Plivo

Example: `https://www2.cs.uic.edu/~i101/SoundFiles/BabyElephantWalk60.wav`

## Testing

1. **Test with Real Phone Numbers**: Use actual phone numbers you have access to
2. **Verify DTMF Input**: Test pressing 1 and 2 at each menu level
3. **Test Invalid Input**: Try pressing invalid digits to verify error handling
4. **Test Both Languages**: Verify English and Spanish flows work correctly
5. **Test Audio Playback**: Ensure audio file plays correctly
6. **Test Call Forwarding**: Verify calls are forwarded to associate number

## Troubleshooting

### Call Not Connecting
- Verify phone number format (include country code, e.g., +1234567890)
- Check Plivo account has sufficient credits
- Verify Plivo phone number is active

### Webhooks Not Receiving
- Ensure `BASE_URL` in `.env` is publicly accessible
- Check ngrok is running (if using for local development)
- Verify webhook URL is correct in Plivo dashboard (if configured)

### Invalid XML Response
- Check Flask app logs for errors
- Verify Plivo XML generation is correct
- Test webhook endpoint manually

### Audio Not Playing
- Verify `AUDIO_FILE_URL` is publicly accessible
- Check audio file format is supported by Plivo
- Test audio URL in browser to ensure it's accessible

## Security Notes

- **Never commit `.env` file** to version control
- Keep your Plivo Auth Token secure
- Use HTTPS for webhook URLs in production
- Validate and sanitize all user inputs

## Dependencies

- `flask==3.0.0` - Web framework
- `plivo==4.30.0` - Plivo Python SDK
- `python-dotenv==1.0.0` - Environment variable management
- `requests==2.31.0` - HTTP requests

## License

This is a demo project for educational purposes.

## Support

For Plivo API documentation, visit: https://www.plivo.com/docs/

For issues with this project, check the code comments and Plivo's official documentation.

