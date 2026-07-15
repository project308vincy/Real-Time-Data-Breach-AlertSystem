"""
Password Strength Checker using HIBP API with k-anonymity
Checks if a password has been exposed in data breaches without sending the full password
"""
import hashlib
import httpx
from typing import Dict
from fastapi import HTTPException


class PasswordChecker:
    def __init__(self):
        self.hibp_api_url = "https://api.pwnedpasswords.com/range"
    
    def check_password_pwned(self, password: str) -> int:
        """
        Check if a password has been exposed in data breaches using k-anonymity
        
        Args:
            password: The password to check (plaintext)
        
        Returns:
            int: Number of times the password has been seen in breaches (0 = safe)
        
        Raises:
            HTTPException: If the API request fails
        """
        # SHA-1 hash the password locally
        sha1_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        
        # Split into prefix (first 5 chars) and suffix (remaining 35 chars)
        prefix = sha1_hash[:5]
        suffix = sha1_hash[5:]
        
        # Query HIBP API with only the prefix (k-anonymity)
        try:
            response = httpx.get(
                f"{self.hibp_api_url}/{prefix}",
                timeout=10.0,
                headers={
                    "User-Agent": "Breach-Alert-System/1.0",
                    "Add-Padding": "true"  # Request padding for additional privacy
                }
            )
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Failed to connect to HIBP API: {str(e)}"
            )
        
        # Parse response - each line is "SUFFIX:COUNT"
        for line in response.text.splitlines():
            line = line.strip()
            if ':' in line:
                line_suffix, count_str = line.split(':')
                if line_suffix == suffix:
                    return int(count_str)
        
        # Password not found in breaches
        return 0
    
    def get_password_strength_advice(self, pwned_count: int) -> Dict[str, str]:
        """
        Get advice based on password exposure count
        
        Args:
            pwned_count: Number of times password has been seen in breaches
        
        Returns:
            Dict with advice message and strength rating
        """
        if pwned_count == 0:
            return {
                "message": "This password has not been found in any known data breaches.",
                "strength": "Good",
                "action": "Still recommended to use a unique, strong password for each account."
            }
        elif pwned_count < 10:
            return {
                "message": f"This password has been seen in {pwned_count} data breach(es).",
                "strength": "Weak",
                "action": "Immediately change this password. Use a password manager to generate a strong, unique password."
            }
        elif pwned_count < 100:
            return {
                "message": f"This password has been seen in {pwned_count} data breaches.",
                "strength": "Very Weak",
                "action": "This password is commonly used and compromised. Change it immediately and enable 2FA."
            }
        else:
            return {
                "message": f"This password has been seen in {pwned_count} data breaches!",
                "strength": "Critical",
                "action": "This is an extremely common, compromised password. Change it immediately on all accounts where it's used."
            }


# Global instance
password_checker = PasswordChecker()
