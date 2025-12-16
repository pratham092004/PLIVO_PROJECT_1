"""
Flask application for Plivo IVR system
Handles outbound calls and IVR webhook callbacks
"""

import os
from flask import Flask, request, render_template, jsonify
from plivo_ivr import PlivoClient
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
plivo_client = PlivoClient()


def get_base_url():
    """Get the base URL for webhook callbacks"""
    # For local development, you'll need to use ngrok or similar
    # For production, use your actual domain
    base_url = os.getenv('BASE_URL', 'http://localhost:5000')
    return base_url


@app.route('/')
def index():
    """Serve the frontend HTML page"""
    return render_template('index.html')


@app.route('/make-call', methods=['POST'])
def make_call():
    """Initiate an outbound call to the specified phone number"""
    try:
        data = request.get_json()
        if not data or 'phone_number' not in data:
            return jsonify({'error': 'Phone number is required'}), 400
        
        phone_number = data['phone_number'].strip()
        
        # Basic phone number validation
        if not phone_number or len(phone_number) < 10:
            return jsonify({'error': 'Invalid phone number format'}), 400
        
        # Get base URL for webhook
        base_url = get_base_url()
        answer_url = f'{base_url}/ivr-webhook?level=1'
        
        # Make outbound call
        response = plivo_client.make_outbound_call(phone_number, answer_url)
        
        # Get call UUID from response (handle different response structures)
        # Plivo API returns calls in a 'calls' list, or may have direct 'call_uuid' attribute
        call_uuid = None
        if hasattr(response, 'calls') and response.calls:
            # Response has a calls list - get the first call's UUID
            if isinstance(response.calls, list) and len(response.calls) > 0:
                first_call = response.calls[0]
                if hasattr(first_call, 'call_uuid'):
                    call_uuid = first_call.call_uuid
                elif isinstance(first_call, dict) and 'call_uuid' in first_call:
                    call_uuid = first_call['call_uuid']
        elif hasattr(response, 'call_uuid'):
            # Direct call_uuid attribute
            call_uuid = response.call_uuid
        elif hasattr(response, 'request_uuid'):
            # Fallback to request_uuid
            call_uuid = response.request_uuid
        
        # If still no UUID found, use a generic message
        if not call_uuid:
            call_uuid = 'Call initiated (UUID not available)'
        
        return jsonify({
            'success': True,
            'message': 'Call initiated successfully',
            'call_uuid': call_uuid,
            'status': 'Calling...'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/ivr-webhook', methods=['POST', 'GET'])
def ivr_webhook():
    """
    Handle Plivo webhook callbacks for IVR navigation
    Returns Plivo XML responses based on call state and user input
    """
    try:
        # Get parameters from query string or form data (Plivo sends as form data)
        level = request.args.get('level') or request.form.get('level')
        language = request.args.get('language') or request.form.get('language')
        digit = request.args.get('Digits') or request.form.get('Digits')
        
        base_url = get_base_url()
        
        # Determine current state and generate appropriate XML
        # Case 1: Initial call answer (no level, no digit)
        if not level and not digit:
            xml = plivo_client.generate_language_menu_xml(base_url)
            return xml, 200, {'Content-Type': 'application/xml'}
        
        # Case 2: Language selection (digit pressed, no language set yet)
        elif digit and not language:
            if digit == '1':
                # English selected - go to action menu
                xml = plivo_client.generate_action_menu_xml('en', base_url)
                return xml, 200, {'Content-Type': 'application/xml'}
            elif digit == '2':
                # Spanish selected - go to action menu
                xml = plivo_client.generate_action_menu_xml('es', base_url)
                return xml, 200, {'Content-Type': 'application/xml'}
            else:
                # Invalid input - repeat language menu
                xml = plivo_client.generate_language_menu_xml(base_url)
                return xml, 200, {'Content-Type': 'application/xml'}
        
        # Case 3: Action selection (digit pressed, language already set)
        elif digit and language:
            if digit == '1':
                # Play audio
                xml = plivo_client.generate_action_response_xml('1', language)
                return xml, 200, {'Content-Type': 'application/xml'}
            elif digit == '2':
                # Forward to associate
                xml = plivo_client.generate_action_response_xml('2', language)
                return xml, 200, {'Content-Type': 'application/xml'}
            else:
                # Invalid input - repeat action menu
                xml = plivo_client.generate_action_menu_xml(language, base_url)
                return xml, 200, {'Content-Type': 'application/xml'}
        
        # Case 4: Redirect from error handling (level set in query)
        elif level == '1':
            xml = plivo_client.generate_language_menu_xml(base_url)
            return xml, 200, {'Content-Type': 'application/xml'}
        elif level == '2' and language:
            xml = plivo_client.generate_action_menu_xml(language, base_url)
            return xml, 200, {'Content-Type': 'application/xml'}
        
        # Default: show language menu
        else:
            xml = plivo_client.generate_language_menu_xml(base_url)
            return xml, 200, {'Content-Type': 'application/xml'}
    
    except Exception as e:
        # Error handling - return a simple error message
        from plivo import plivoxml
        response = plivoxml.ResponseElement()
        response.add(
            plivoxml.SpeakElement(
                "An error occurred. Please try again later.",
                language='en-US',
                voice='MAN'
            )
        )
        return response.to_string(), 200, {'Content-Type': 'application/xml'}


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

