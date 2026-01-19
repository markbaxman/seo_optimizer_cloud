"""WordPress REST API Client"""

import requests
from typing import List, Dict, Any, Optional
from requests.auth import HTTPBasicAuth
import time

class WordPressClient:
    """Client for interacting with WordPress REST API"""

    def __init__(self, url: str, username: str, app_password: str):
        """
        Initialize WordPress client

        Args:
            url: WordPress site URL
            username: WordPress username
            app_password: WordPress application password
        """
        self.base_url = url.rstrip('/')
        self.api_url = f"{self.base_url}/wp-json/wp/v2"
        self.auth = HTTPBasicAuth(username, app_password)
        self.session = requests.Session()
        self.session.auth = self.auth

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make HTTP request to WordPress API with retry logic"""
        url = f"{self.api_url}/{endpoint}"
        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                response = self.session.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json() if response.content else {}
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                    continue
                raise Exception(f"WordPress API request failed: {str(e)}")

    # Posts Management
    def get_posts(self, per_page: int = 100, page: int = 1, status: str = 'publish') -> List[Dict[str, Any]]:
        """Get all posts from WordPress"""
        params = {
            'per_page': per_page,
            'page': page,
            'status': status
        }
        return self._make_request('GET', 'posts', params=params)

    def get_post(self, post_id: int) -> Dict[str, Any]:
        """Get a single post by ID"""
        return self._make_request('GET', f'posts/{post_id}')

    def create_post(self, title: str, content: str, status: str = 'draft',
                   categories: Optional[List[int]] = None,
                   tags: Optional[List[int]] = None,
                   featured_media: Optional[int] = None,
                   excerpt: Optional[str] = None) -> Dict[str, Any]:
        """Create a new post"""
        data = {
            'title': title,
            'content': content,
            'status': status,
            'excerpt': excerpt or ''
        }

        if categories:
            data['categories'] = categories
        if tags:
            data['tags'] = tags
        if featured_media:
            data['featured_media'] = featured_media

        return self._make_request('POST', 'posts', json=data)

    def update_post(self, post_id: int, **kwargs) -> Dict[str, Any]:
        """Update an existing post"""
        return self._make_request('POST', f'posts/{post_id}', json=kwargs)

    def delete_post(self, post_id: int, force: bool = False) -> Dict[str, Any]:
        """Delete a post"""
        params = {'force': force}
        return self._make_request('DELETE', f'posts/{post_id}', params=params)

    # Pages Management
    def get_pages(self, per_page: int = 100, page: int = 1) -> List[Dict[str, Any]]:
        """Get all pages from WordPress"""
        params = {
            'per_page': per_page,
            'page': page
        }
        return self._make_request('GET', 'pages', params=params)

    def get_page(self, page_id: int) -> Dict[str, Any]:
        """Get a single page by ID"""
        return self._make_request('GET', f'pages/{page_id}')

    def create_page(self, title: str, content: str, status: str = 'publish',
                   parent: Optional[int] = None) -> Dict[str, Any]:
        """Create a new page"""
        data = {
            'title': title,
            'content': content,
            'status': status
        }

        if parent:
            data['parent'] = parent

        return self._make_request('POST', 'pages', json=data)

    def update_page(self, page_id: int, **kwargs) -> Dict[str, Any]:
        """Update an existing page"""
        return self._make_request('POST', f'pages/{page_id}', json=kwargs)

    # Categories Management
    def get_categories(self, per_page: int = 100) -> List[Dict[str, Any]]:
        """Get all categories"""
        params = {'per_page': per_page}
        return self._make_request('GET', 'categories', params=params)

    def create_category(self, name: str, description: str = '',
                       parent: Optional[int] = None) -> Dict[str, Any]:
        """Create a new category"""
        data = {
            'name': name,
            'description': description
        }

        if parent:
            data['parent'] = parent

        return self._make_request('POST', 'categories', json=data)

    # Tags Management
    def get_tags(self, per_page: int = 100) -> List[Dict[str, Any]]:
        """Get all tags"""
        params = {'per_page': per_page}
        return self._make_request('GET', 'tags', params=params)

    def create_tag(self, name: str, description: str = '') -> Dict[str, Any]:
        """Create a new tag"""
        data = {
            'name': name,
            'description': description
        }
        return self._make_request('POST', 'tags', json=data)

    # Media Management
    def get_media(self, per_page: int = 100) -> List[Dict[str, Any]]:
        """Get all media items"""
        params = {'per_page': per_page}
        return self._make_request('GET', 'media', params=params)

    def upload_media(self, file_path: str, title: str = '',
                    alt_text: str = '', caption: str = '') -> Dict[str, Any]:
        """Upload media file to WordPress"""
        with open(file_path, 'rb') as f:
            files = {'file': f}
            headers = {}

            if title:
                headers['Content-Disposition'] = f'attachment; filename="{title}"'

            response = self.session.post(
                f"{self.api_url}/media",
                files=files,
                headers=headers
            )
            response.raise_for_status()
            media = response.json()

            # Update alt text and caption if provided
            if alt_text or caption:
                update_data = {}
                if alt_text:
                    update_data['alt_text'] = alt_text
                if caption:
                    update_data['caption'] = caption

                self._make_request('POST', f"media/{media['id']}", json=update_data)

            return media

    def upload_media_from_url(self, url: str, title: str = '',
                             alt_text: str = '', caption: str = '') -> Dict[str, Any]:
        """Download and upload media from URL"""
        import tempfile
        import os

        # Download the image
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # Save to temporary file
        suffix = os.path.splitext(url)[1] or '.jpg'
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            tmp_file.write(response.content)
            tmp_path = tmp_file.name

        try:
            # Upload to WordPress
            return self.upload_media(tmp_path, title, alt_text, caption)
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    # Users Management
    def get_current_user(self) -> Dict[str, Any]:
        """Get current authenticated user"""
        return self._make_request('GET', 'users/me')

    # Settings
    def get_settings(self) -> Dict[str, Any]:
        """Get site settings"""
        return self._make_request('GET', 'settings')

    # Menus (requires WP-REST-API V2 Menus plugin or WordPress 5.9+)
    def get_menus(self) -> List[Dict[str, Any]]:
        """Get all menus (if supported)"""
        try:
            return self._make_request('GET', 'menus')
        except:
            return []

    # Search
    def search(self, query: str, subtype: str = 'post') -> List[Dict[str, Any]]:
        """Search for content"""
        params = {
            'search': query,
            'subtype': subtype
        }
        try:
            return self._make_request('GET', 'search', params=params)
        except:
            return []

    # Health Check
    def test_connection(self) -> bool:
        """Test WordPress API connection"""
        try:
            self.get_current_user()
            return True
        except:
            return False
