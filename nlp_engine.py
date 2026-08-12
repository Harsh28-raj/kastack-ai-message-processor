import re
import datetime
from typing import Dict, Any, List, Tuple

class LocalNLPEngine:
    """
    100% Local NLP Pipeline running locally without any external LLM APIs.
    Uses Rule-Based Pattern Matching, Heuristic Scoring, and Regex Parser.
    """
    
    def __init__(self):
        # Category Pattern Rules
        self.category_patterns = {
            "sensitive_information": [
                r'\b(otp|pin|password|passwd|pwd|secret|auth[_\s]?token|api[_\s]?key)\b',
                r'\b(card\s*number|cvv|account\s*number|ssn|aadhaar|pan\s*card)\b',
                r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # Credit Card regex
                r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'                # Indian PAN format
            ],
            "action_required": [
                r'\b(please|kindly|submit|send|review|complete|verify|update|action|urgently|do\s+this|fix)\b',
                r'\b(due\s+by|deadline|by\s+eod|asap)\b'
            ],
            "meeting_event": [
                r'\b(meeting|zoom|google\bmeet|teams\bcall|webinar|schedule|calendar|sync|conference|discussion)\b',
                r'\b(today\s+at|tomorrow\s+at|pm|am|est|ist)\b'
            ],
            "promotional": [
                r'\b(discount|sale|off|free|subscribe|offer|deal|coupon|buy\s+now|limited\s+time)\b',
                r'\b(click\s+here|unsub|unsubscribe)\b'
            ],
            "personal_information": [
                r'\b(my\s+address|my\s+phone|personal\s+email|home\s+address|my\s+dob|date\s+of\s+birth)\b'
            ]
        }

    def detect_and_mask_sensitivity(self, message: str, msg_id: str = "DEMO_001") -> Dict[str, Any]:
        masked_text = message
        is_sensitive = False
        detected_type = "none"
        risk_level = "low"
        rec_action = "none"

        # 1. OTP / PIN Detection & Masking
        if re.search(r'(?i)\b(otp|one time password|pin|verification code)\b', message):
            is_sensitive = True
            detected_type = "one_time_password"
            risk_level = "high"
            rec_action = "do_not_store"
            # Replaces any 4 to 8 digit number (including hyphenated like 482193-50) with ******
            masked_text = re.sub(r'\b\d{4,8}(?:-\d+)?\b', '******', masked_text)

        # 2. Financial Details (Card / Account numbers)
        elif re.search(r'(?i)\b(card|account|bank|cvv|credit|debit)\b', message):
            is_sensitive = True
            detected_type = "financial_details"
            risk_level = "critical"
            rec_action = "do_not_store"
            # Mask space/hyphen-separated card numbers (e.g. 4111 1111 1111 1111-92)
            masked_text = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}(?:-\d+)?\b', '[MASKED_CARD]', masked_text)
            # Mask continuous 10-16 digit numbers
            masked_text = re.sub(r'\b\d{10,16}\b', '[MASKED_CARD]', masked_text)
            # Mask CVV
            masked_text = re.sub(r'(?i)cvv[\s:=]*\d{3,4}', 'cvv: ***', masked_text)

        # 3. Passwords & Tokens
        elif re.search(r'(?i)\b(password|passcode|secret|api_key|token)\b', message):
            is_sensitive = True
            detected_type = "credentials_or_token"
            risk_level = "critical"
            rec_action = "do_not_send_to_external_service"
            masked_text = re.sub(r'(?i)(\b(password|passcode|secret|key|token)\b[\s:=]*)\S+', r'\1[REDACTED]', masked_text)

        return {
            "is_sensitive": is_sensitive,
            "details": {
                "message_id": msg_id,
                "sensitivity_type": detected_type,
                "risk": risk_level,
                "masked_text": masked_text,
                "recommended_action": rec_action
            },
            "masked_output": masked_text
        }

    def classify_message(self, message: str, msg_id: str) -> Dict[str, Any]:
        """Classifies message into one of 6 mandatory categories."""
        res = self.detect_and_mask_sensitivity(message, msg_id)
        
        if res["is_sensitive"]:
            return {
                "message_id": msg_id,
                "category": "sensitive_information",
                "confidence": 0.98,
                "reason": f"Detected sensitive data pattern ({res['details']['sensitivity_type']})."
            }

        text_lower = message.lower()
        
        # Check Meeting/Event
        for pat in self.category_patterns["meeting_event"]:
            if re.search(pat, text_lower):
                return {
                    "message_id": msg_id,
                    "category": "meeting_event",
                    "confidence": 0.89,
                    "reason": "Contains event/meeting keywords or time scheduling indicator."
                }

        # Check Action Required
        for pat in self.category_patterns["action_required"]:
            if re.search(pat, text_lower):
                return {
                    "message_id": msg_id,
                    "category": "action_required",
                    "confidence": 0.91,
                    "reason": "Message requests user action, task submission, or review."
                }

        # Check Promotional
        for pat in self.category_patterns["promotional"]:
            if re.search(pat, text_lower):
                return {
                    "message_id": msg_id,
                    "category": "promotional",
                    "confidence": 0.88,
                    "reason": "Contains marketing, offer, or promotional language."
                }

        # Check Personal Info
        for pat in self.category_patterns["personal_information"]:
            if re.search(pat, text_lower):
                return {
                    "message_id": msg_id,
                    "category": "personal_information",
                    "confidence": 0.85,
                    "reason": "Contains private personal contact or detail disclosures."
                }

        # Default fallback: General Information
        return {
            "message_id": msg_id,
            "category": "general_information",
            "confidence": 0.75,
            "reason": "Informational content without explicit actions, events, or sensitive data."
        }

    def extract_task_or_event(self, msg_id: str, message: str, sender: str, category: str, item_counter: int) -> Dict[str, Any]:
        """Extracts task or event details. Strictly leaves missing attributes as null/unresolved."""
        if category not in ["action_required", "meeting_event"]:
            return None

        is_event = (category == "meeting_event")
        item_type = "event" if is_event else "task"
        prefix = "EVENT" if is_event else "TASK"
        item_id = f"{prefix}_{item_counter:03d}"

        # Extract Date (YYYY-MM-DD)
        date_match = re.search(r'\b(20\d{2}-\d{2}-\d{2})\b', message)
        deadline = date_match.group(1) if date_match else None

        # Extract Time (e.g. 10:00 AM, 3 PM, 14:30)
        time_match = re.search(r'\b(\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm))\b', message)
        time_val = time_match.group(1) if time_match else None

        # Extract Priority
        priority = "medium"
        if re.search(r'(?i)\b(urgent|asap|high priority|critical|immediately)\b', message):
            priority = "high"
            
        return {
            "item_id": item_id,
            "type": item_type,
            "title": message[:50] + "..." if len(message) > 50 else message,
            "description": message,
            "deadline": deadline,
            "time": time_val,
            "person": sender if sender else None,
            "priority": priority,
            "source_message_id": msg_id
        }
