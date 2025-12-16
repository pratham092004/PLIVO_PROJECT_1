"""
Plivo IVR Client and XML Generation
Handles outbound calls and generates Plivo XML for IVR menu navigation
"""

import os
from plivo import plivoxml
from plivo.rest import Client
from dotenv import load_dotenv

load_dotenv()


class PlivoClient:
    """Client for interacting with Plivo API and generating IVR XML responses"""
    
    def __init__(self):
        """Initialize Plivo client with credentials from environment variables"""
        self.auth_id = os.getenv('PLIVO_AUTH_ID')
        self.auth_token = os.getenv('PLIVO_AUTH_TOKEN')
        self.plivo_number = os.getenv('PLIVO_PHONE_NUMBER')
        self.associate_number = os.getenv('ASSOCIATE_PHONE_NUMBER')
        self.audio_url = os.getenv('AUDIO_FILE_URL')
        
        if not all([self.auth_id, self.auth_token, self.plivo_number]):
            raise ValueError("Missing required Plivo credentials in environment variables")
        
        self.client = Client(self.auth_id, self.auth_token)
    
    def make_outbound_call(self, to_number, answer_url):
        """
        Initiate an outbound call using Plivo API
        
        Args:
            to_number: Target phone number to call
            answer_url: URL to handle the call when answered (webhook endpoint)
        
        Returns:
            Response from Plivo API
        """
        try:
            response = self.client.calls.create(
                from_=self.plivo_number,
                to_=to_number,
                answer_url=answer_url,
                answer_method='POST'
            )
            return response
        except Exception as e:
            raise Exception(f"Failed to make outbound call: {str(e)}")
    
    def generate_language_menu_xml(self, base_url):
        """
        Generate XML for Level 1: Language selection menu
        
        Args:
            base_url: Base URL for webhook callbacks
        
        Returns:
            Plivo XML string
        """
        response = plivoxml.ResponseElement()
        
        # Welcome message and prompt
        get_digits = plivoxml.GetDigitsElement(
            action=f'{base_url}/ivr-webhook',
            method='POST',
            timeout=10,
            num_digits=1,
            retries=3
        )
        get_digits.add(
            plivoxml.SpeakElement(
                "Welcome. Press 1 for English. Press 2 for Spanish.",
                language='en-US',
                voice='MAN'
            )
        )
        response.add(get_digits)
        
        # If no input or invalid, repeat
        response.add(
            plivoxml.SpeakElement(
                "Invalid input. Please try again.",
                language='en-US',
                voice='MAN'
            )
        )
        response.add(
            plivoxml.RedirectElement(f'{base_url}/ivr-webhook?level=1')
        )
        
        return response.to_string()
    
    def generate_action_menu_xml(self, language, base_url):
        """
        Generate XML for Level 2: Action selection menu
        
        Args:
            language: Selected language ('en' or 'es')
            base_url: Base URL for webhook callbacks
        
        Returns:
            Plivo XML string
        """
        response = plivoxml.ResponseElement()
        
        if language == 'en':
            prompt = "Press 1 to play a message. Press 2 to speak with an associate."
            error_msg = "Invalid input. Please try again."
        else:  # Spanish
            prompt = "Presione 1 para escuchar un mensaje. Presione 2 para hablar con un asociado."
            error_msg = "Entrada inválida. Por favor intente de nuevo."
        
        # Action menu prompt
        get_digits = plivoxml.GetDigitsElement(
            action=f'{base_url}/ivr-webhook?language={language}',
            method='POST',
            timeout=10,
            num_digits=1,
            retries=3
        )
        get_digits.add(
            plivoxml.SpeakElement(
                prompt,
                language='en-US' if language == 'en' else 'es-ES',
                voice='MAN'
            )
        )
        response.add(get_digits)
        
        # If no input or invalid, repeat
        response.add(
            plivoxml.SpeakElement(
                error_msg,
                language='en-US' if language == 'en' else 'es-ES',
                voice='MAN'
            )
        )
        response.add(
            plivoxml.RedirectElement(f'{base_url}/ivr-webhook?level=2&language={language}')
        )
        
        return response.to_string()
    
    def generate_action_response_xml(self, digit, language):
        """
        Generate XML for executing the selected action
        
        Args:
            digit: DTMF digit pressed ('1' for audio, '2' for forward)
            language: Selected language ('en' or 'es')
        
        Returns:
            Plivo XML string
        """
        response = plivoxml.ResponseElement()
        
        if digit == '1':
            # Play audio file
            if self.audio_url:
                response.add(
                    plivoxml.PlayElement(self.audio_url)
                )
            else:
                # Fallback message if audio URL not configured
                if language == 'en':
                    response.add(
                        plivoxml.SpeakElement(
                            "Thank you for calling. Have a great day!",
                            language='en-US',
                            voice='MAN'
                        )
                    )
                else:
                    response.add(
                        plivoxml.SpeakElement(
                            "Gracias por llamar. Que tenga un buen día!",
                            language='es-ES',
                            voice='MAN'
                        )
                    )
        
        elif digit == '2':
            # Forward to associate
            dial = plivoxml.DialElement(
                caller_id=self.plivo_number,
                caller_name='IVR System'
            )
            dial.add(
                plivoxml.NumberElement(self.associate_number)
            )
            response.add(dial)
        
        else:
            # Invalid input - redirect back to action menu
            if language == 'en':
                response.add(
                    plivoxml.SpeakElement(
                        "Invalid input. Redirecting to main menu.",
                        language='en-US',
                        voice='MAN'
                    )
                )
            else:
                response.add(
                    plivoxml.SpeakElement(
                        "Entrada inválida. Redirigiendo al menú principal.",
                        language='es-ES',
                        voice='MAN'
                    )
                )
            # Note: This will need base_url, but we'll handle redirect in Flask route
        
        return response.to_string()

