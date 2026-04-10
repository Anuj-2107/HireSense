"""
Location detection and validation utilities.
Identifies user's location for region-specific job recommendations.
"""

import requests
from typing import Dict, Optional, Tuple

class LocationDetector:
    """Detect and validate user location from various sources"""
    
    # GeoIP2 Lite Database (free alternative sources)
    GEOLOCATION_APIS = {
        'ipapi': 'ipapi.co',
        'ip2location': 'ip-api.com',
        'geoip': 'geoip-db.com'
    }
    
    # Fallback countries list
    DEFAULT_COUNTRIES = [
        'India', 'United States', 'United Kingdom', 'Canada', 
        'Australia', 'Germany', 'France', 'Japan', 'Singapore', 'UAE'
    ]
    
    @staticmethod
    def detect_from_ip(user_ip: str, timeout: int = 3) -> Optional[Dict]:
        """
        Detect location from IP address using free geolocation API
        
        Args:
            user_ip: User's IP address
            timeout: Request timeout in seconds
            
        Returns:
            Dictionary with location info or None
        """
        if not user_ip or user_ip == '127.0.0.1' or user_ip.startswith('192.168'):
            return None
        
        try:
            # Try ipapi.co (most reliable free option)
            response = requests.get(
                f'https://ipapi.co/{user_ip}/json/',
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'country': data.get('country_name', 'Unknown'),
                    'country_code': data.get('country_code', ''),
                    'city': data.get('city', 'Unknown'),
                    'region': data.get('region', 'Unknown'),
                    'latitude': data.get('latitude'),
                    'longitude': data.get('longitude'),
                    'timezone': data.get('timezone'),
                    'accuracy': 'High'
                }
        except Exception as e:
            print(f"Error detecting location from IP: {e}")
        
        # Fallback to secondary API
        try:
            response = requests.get(
                f'http://ip-api.com/json/{user_ip}?fields=country,city,timezone,countryCode',
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'country': data.get('country', 'Unknown'),
                    'country_code': data.get('countryCode', ''),
                    'city': data.get('city', 'Unknown'),
                    'timezone': data.get('timezone'),
                    'accuracy': 'Medium'
                }
        except Exception as e:
            print(f"Error with fallback geolocation API: {e}")
        
        return None
    
    @staticmethod
    def detect_from_headers(headers: Dict) -> Optional[Dict]:
        """
        Attempt to detect location from request headers
        
        Args:
            headers: Request headers from Flask
            
        Returns:
            Dictionary with location info or None
        """
        try:
            # Check for CloudFlare headers
            cf_country = headers.get('CF-IPCountry')
            if cf_country and cf_country != 'XX':
                return {
                    'country_code': cf_country,
                    'source': 'CloudFlare',
                    'accuracy': 'Medium'
                }
            
            # Check for GeoIP headers
            geoip = headers.get('GeoIP')
            if geoip:
                return {
                    'location': geoip,
                    'source': 'GeoIP',
                    'accuracy': 'Low'
                }
        except Exception as e:
            print(f"Error parsing headers: {e}")
        
        return None
    
    @staticmethod
    def country_code_to_name(country_code: str) -> str:
        """Convert country code to country name"""
        country_mapping = {
            'IN': 'India',
            'US': 'United States',
            'GB': 'United Kingdom',
            'CA': 'Canada',
            'AU': 'Australia',
            'DE': 'Germany',
            'FR': 'France',
            'JP': 'Japan',
            'SG': 'Singapore',
            'AE': 'UAE',
            'NL': 'Netherlands',
            'XX': 'Unknown'
        }
        return country_mapping.get(country_code.upper(), 'Unknown')
    
    @staticmethod
    def normalize_country_name(country: str) -> str:
        """Normalize country name to standard format"""
        country_variants = {
            'india': 'India',
            'in': 'India',
            'us': 'United States',
            'usa': 'United States',
            'united states': 'United States',
            'america': 'United States',
            'uk': 'United Kingdom',
            'gb': 'United Kingdom',
            'england': 'United Kingdom',
            'britain': 'United Kingdom',
            'united kingdom': 'United Kingdom',
            'ca': 'Canada',
            'canada': 'Canada',
            'au': 'Australia',
            'australia': 'Australia',
            'de': 'Germany',
            'germany': 'Germany',
            'fr': 'France',
            'france': 'France',
            'jp': 'Japan',
            'japan': 'Japan',
            'sg': 'Singapore',
            'singapore': 'Singapore',
            'ae': 'UAE',
            'uae': 'UAE',
            'dubai': 'UAE',
            'nl': 'Netherlands',
            'netherlands': 'Netherlands',
        }
        return country_variants.get(country.lower().strip(), country)
    
    @staticmethod
    def is_valid_country(country: str) -> bool:
        """Validate if country is supported"""
        # Common supported countries for job search
        SUPPORTED_COUNTRIES = {
            'united states', 'india', 'uk', 'canada', 'australia',
            'germany', 'france', 'singapore', 'uae', 'japan', 'brazil'
        }
        normalized = LocationDetector.normalize_country_name(country)
        return normalized in SUPPORTED_COUNTRIES


class LocationValidator:
    """Validate location data"""
    
    @staticmethod
    def validate_country(country: str) -> Tuple[bool, str]:
        """
        Validate country name
        
        Returns:
            Tuple of (is_valid, normalized_country)
        """
        if not country or not isinstance(country, str):
            return False, 'India'  # Default fallback
        
        normalized = LocationDetector.normalize_country_name(country)
        is_valid = LocationDetector.is_valid_country(normalized)
        
        return is_valid, normalized if is_valid else 'India'
    
    @staticmethod
    def validate_ip(ip: str) -> bool:
        """Validate IP address format"""
        if not ip or not isinstance(ip, str):
            return False
        
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return False
            
            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False
            
            return True
        except (ValueError, AttributeError):
            return False
    
    @staticmethod
    def validate_location_data(location_data: Dict) -> bool:
        """Validate location data structure"""
        if not location_data or not isinstance(location_data, dict):
            return False
        
        required_fields = ['country']
        for field in required_fields:
            if field not in location_data:
                return False
        
        return True


class LocationSanitizer:
    """Sanitize user-provided location data"""
    
    @staticmethod
    def sanitize_country(country: str, max_length: int = 50) -> str:
        """Sanitize country input"""
        if not country:
            return 'India'  # Default
        
        # Remove special characters and limit length
        sanitized = ''.join(c for c in country if c.isalnum() or c.isspace())
        sanitized = sanitized[:max_length].strip()
        
        normalized = LocationDetector.normalize_country_name(sanitized)
        return normalized
    
    @staticmethod
    def sanitize_location_data(location_data: Dict) -> Dict:
        """Sanitize entire location data object"""
        if not isinstance(location_data, dict):
            return {'country': 'India'}
        
        sanitized = {}
        
        # Sanitize country
        if 'country' in location_data:
            sanitized['country'] = LocationSanitizer.sanitize_country(
                str(location_data['country'])
            )
        else:
            sanitized['country'] = 'India'
        
        # Sanitize city (if present)
        if 'city' in location_data:
            city = str(location_data['city'])
            sanitized['city'] = ''.join(c for c in city if c.isalnum() or c.isspace())[:50]
        
        # Keep country code if valid
        if 'country_code' in location_data:
            code = str(location_data['country_code']).upper()[:3]
            if code.isalpha():
                sanitized['country_code'] = code
        
        return sanitized


class LocationCache:
    """Cache location detection results to reduce API calls"""
    
    _cache = {}
    _max_entries = 100
    
    @staticmethod
    def get(ip: str) -> Optional[Dict]:
        """Get cached location for IP"""
        return LocationCache._cache.get(ip)
    
    @staticmethod
    def set(ip: str, location_data: Dict) -> None:
        """Cache location data for IP"""
        if len(LocationCache._cache) >= LocationCache._max_entries:
            # Remove oldest entry (FIFO)
            LocationCache._cache.pop(next(iter(LocationCache._cache)))
        
        LocationCache._cache[ip] = location_data
    
    @staticmethod
    def clear() -> None:
        """Clear cache"""
        LocationCache._cache.clear()
