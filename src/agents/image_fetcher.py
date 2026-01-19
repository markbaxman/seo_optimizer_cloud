"""Image Fetcher using Unsplash API"""

import requests
from typing import List, Dict, Any, Optional
import time
from ..wordpress_client import WordPressClient

class ImageFetcher:
    """Fetches and uploads images from Unsplash"""

    def __init__(self, wp_client: WordPressClient, unsplash_api_key: str):
        self.wp_client = wp_client
        self.api_key = unsplash_api_key
        self.base_url = "https://api.unsplash.com"

    def search_images(self, query: str, count: int = 5) -> List[Dict[str, Any]]:
        """Search for images on Unsplash"""
        url = f"{self.base_url}/search/photos"

        params = {
            'query': query,
            'per_page': count,
            'orientation': 'landscape',
            'client_id': self.api_key
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            images = []
            for result in data.get('results', []):
                images.append({
                    'id': result['id'],
                    'url': result['urls']['regular'],
                    'download_url': result['urls']['full'],
                    'alt_description': result.get('alt_description', query),
                    'photographer': result['user']['name'],
                    'photographer_url': result['user']['links']['html'],
                    'unsplash_url': result['links']['html'],
                    'width': result['width'],
                    'height': result['height']
                })

            return images

        except Exception as e:
            raise Exception(f"Failed to search Unsplash images: {str(e)}")

    def download_and_upload_image(self, image_data: Dict[str, Any],
                                  title: str = "") -> Dict[str, Any]:
        """Download image from Unsplash and upload to WordPress"""

        # Trigger download tracking (required by Unsplash API)
        self._trigger_download(image_data['id'])

        # Create attribution text
        photographer = image_data['photographer']
        photographer_url = image_data['photographer_url']
        unsplash_url = image_data['unsplash_url']

        attribution = f"Photo by <a href=\"{photographer_url}?utm_source=budgiehub&utm_medium=referral\">{photographer}</a> on <a href=\"{unsplash_url}?utm_source=budgiehub&utm_medium=referral\">Unsplash</a>"

        alt_text = image_data['alt_description'] or title or "Budgie"
        caption = attribution

        try:
            # Upload to WordPress
            media = self.wp_client.upload_media_from_url(
                url=image_data['download_url'],
                title=title or alt_text,
                alt_text=alt_text,
                caption=caption
            )

            return {
                'id': media['id'],
                'url': media['source_url'],
                'alt_text': alt_text,
                'caption': caption,
                'attribution': attribution
            }

        except Exception as e:
            raise Exception(f"Failed to download and upload image: {str(e)}")

    def fetch_images_for_article(self, topic: str, count: int = 3) -> List[Dict[str, Any]]:
        """Fetch multiple images for an article"""

        # Try main topic search
        images = self.search_images(topic, count)

        # If not enough images, try related searches
        if len(images) < count:
            related_queries = self._generate_related_queries(topic)
            for query in related_queries:
                if len(images) >= count:
                    break
                additional = self.search_images(query, count - len(images))
                images.extend(additional)

        uploaded_images = []
        for i, image in enumerate(images[:count]):
            try:
                # Add delay to respect rate limits
                if i > 0:
                    time.sleep(1)

                uploaded = self.download_and_upload_image(
                    image,
                    title=f"{topic} - Image {i + 1}"
                )
                uploaded_images.append(uploaded)

            except Exception as e:
                print(f"Warning: Failed to upload image {i + 1}: {str(e)}")
                continue

        return uploaded_images

    def add_images_to_content(self, content: str, images: List[Dict[str, Any]]) -> str:
        """Insert images into content at appropriate positions"""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(content, 'html.parser')

        # Find all H2 headings
        headings = soup.find_all('h2')

        if not headings or not images:
            return content

        # Calculate positions to insert images
        positions = []
        if len(headings) >= len(images):
            # Distribute images evenly
            step = len(headings) // (len(images) + 1)
            for i in range(len(images)):
                positions.append((i + 1) * step)
        else:
            # Insert after each heading
            positions = list(range(len(headings)))

        # Insert images after headings
        for i, pos in enumerate(positions[:len(images)]):
            if pos < len(headings):
                image = images[i]
                img_html = soup.new_tag('figure', attrs={'class': 'wp-block-image'})

                img_tag = soup.new_tag('img',
                                      src=image['url'],
                                      alt=image['alt_text'],
                                      attrs={'class': 'wp-image-' + str(image['id'])})
                img_html.append(img_tag)

                # Add caption
                if image.get('caption'):
                    figcaption = soup.new_tag('figcaption')
                    # Parse attribution HTML
                    caption_soup = BeautifulSoup(image['caption'], 'html.parser')
                    figcaption.append(caption_soup)
                    img_html.append(figcaption)

                # Insert after heading
                headings[pos].insert_after(img_html)

        return str(soup)

    def set_featured_image(self, post_id: int, images: List[Dict[str, Any]]) -> bool:
        """Set the first image as featured image for a post"""
        if not images:
            return False

        try:
            self.wp_client.update_post(
                post_id,
                featured_media=images[0]['id']
            )
            return True
        except Exception as e:
            print(f"Warning: Failed to set featured image: {str(e)}")
            return False

    def _trigger_download(self, image_id: str):
        """Trigger download tracking as required by Unsplash API"""
        url = f"{self.base_url}/photos/{image_id}/download"
        params = {'client_id': self.api_key}

        try:
            requests.get(url, params=params, timeout=5)
        except:
            # Non-critical, just log
            pass

    def _generate_related_queries(self, topic: str) -> List[str]:
        """Generate related search queries for budgie images"""
        base_queries = [
            'budgie',
            'budgerigar',
            'parakeet',
            'pet bird',
            'colorful parrot'
        ]

        # Combine topic with base queries
        queries = []
        topic_lower = topic.lower()

        if 'budgie' not in topic_lower and 'budgerigar' not in topic_lower:
            queries.extend(base_queries)

        # Add specific related terms based on topic
        topic_keywords = {
            'food': ['bird food', 'seeds', 'vegetables'],
            'cage': ['bird cage', 'aviary', 'bird home'],
            'toy': ['bird toy', 'perch', 'bird playground'],
            'health': ['veterinarian bird', 'healthy bird'],
            'training': ['bird training', 'tame bird'],
            'behavior': ['bird behavior', 'playing bird'],
            'breed': ['bird breeding', 'baby bird']
        }

        for keyword, related in topic_keywords.items():
            if keyword in topic_lower:
                queries.extend(related)
                break

        return queries[:3]

    def optimize_image_attribution(self, caption: str) -> str:
        """Ensure proper Unsplash attribution format"""
        # Unsplash attribution is already handled in download_and_upload_image
        return caption
