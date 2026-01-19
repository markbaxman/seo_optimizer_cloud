"""Content Generator using Claude API for Phase 3: Content Creation & Improvement"""

from typing import List, Dict, Any, Optional
import anthropic
from ..wordpress_client import WordPressClient
from ..config import config
from ..utils.helpers import count_words, generate_slug

class ContentGenerator:
    """Generates and improves content using Claude API"""

    def __init__(self, wp_client: WordPressClient, anthropic_api_key: str):
        self.wp_client = wp_client
        self.client = anthropic.Anthropic(api_key=anthropic_api_key)
        self.model = "claude-3-5-sonnet-20241022"

    def generate_article(self, topic: str, target_length: int = 2000,
                        related_posts: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Generate a complete article on a given topic"""

        # Build context from related posts
        context = ""
        if related_posts:
            context = "\n\nExisting related articles on the site:\n"
            for post in related_posts[:5]:
                context += f"- {post['title']['rendered']}\n"

        prompt = f"""You are an expert content writer for {config.SITE_NAME}, a website about {config.SITE_NICHE}.

Write a comprehensive, helpful article about: {topic}

Requirements:
- Length: {target_length}-{target_length + 500} words
- Include 5-7 H2 headings with descriptive, keyword-rich titles
- Write in a friendly, informative tone
- Include practical tips and actionable advice
- Make it engaging and easy to read
- Use short paragraphs (3-4 sentences maximum)
- Include specific examples where relevant
- End with a conclusion and call-to-action

IMPORTANT - AdSense Compliance:
- Content must be original and helpful
- No adult content, violence, hate speech, gambling, weapons, or illegal activities
- Factually accurate information only
- For health topics, always include disclaimer to consult an avian veterinarian
- No clickbait or misleading information
- Family-friendly language

{context}

Format the article as HTML with proper heading tags (h2, h3) and paragraph tags.
Include a meta description (150-160 characters) and 5-7 relevant keywords.

Return ONLY valid HTML content without any markdown formatting or code blocks."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text

            # Extract metadata if present (keywords, meta description)
            meta_description = self._extract_meta_description(content)
            keywords = self._extract_keywords(content)

            # Clean content (remove metadata markers if present)
            clean_content = self._clean_generated_content(content)

            return {
                'title': topic,
                'content': clean_content,
                'meta_description': meta_description,
                'keywords': keywords,
                'word_count': count_words(clean_content),
                'slug': generate_slug(topic)
            }

        except Exception as e:
            raise Exception(f"Failed to generate article: {str(e)}")

    def improve_article(self, post: Dict[str, Any], issues: List[str]) -> Dict[str, Any]:
        """Improve an existing article based on identified issues"""

        current_title = post['title']['rendered']
        current_content = post['content']['rendered']
        current_length = count_words(current_content)

        issues_text = "\n".join([f"- {issue}" for issue in issues])

        prompt = f"""You are improving an article for {config.SITE_NAME}, a website about {config.SITE_NICHE}.

Current Article Title: {current_title}
Current Word Count: {current_length}
Target Word Count: {config.TARGET_CONTENT_LENGTH}

Issues to fix:
{issues_text}

Current Content:
{current_content}

Please improve this article by:
1. Fixing all identified issues
2. Expanding content to meet target word count if needed
3. Improving readability and engagement
4. Adding more practical tips and examples
5. Ensuring proper heading structure (H2, H3)
6. Breaking up long paragraphs
7. Making sure it's AdSense-compliant (family-friendly, accurate, helpful)

For health topics, include this disclaimer at the end:
"**Important:** This information is for educational purposes only. Always consult with a qualified avian veterinarian for specific health concerns about your budgie."

Return ONLY the improved HTML content without any markdown formatting or code blocks."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            improved_content = response.content[0].text
            clean_content = self._clean_generated_content(improved_content)

            return {
                'title': current_title,
                'content': clean_content,
                'word_count': count_words(clean_content),
                'improvements': issues
            }

        except Exception as e:
            raise Exception(f"Failed to improve article: {str(e)}")

    def generate_topic_ideas(self, existing_topics: List[str], count: int = 10) -> List[str]:
        """Generate new article topic ideas"""

        existing_list = "\n".join([f"- {topic}" for topic in existing_topics[:20]])

        prompt = f"""You are a content strategist for {config.SITE_NAME}, a website about {config.SITE_NICHE}.

Existing articles on the site:
{existing_list}

Generate {count} new article topic ideas that:
1. Are different from existing content
2. Are highly relevant to budgie owners
3. Answer common questions or solve problems
4. Are specific and actionable (not too broad)
5. Have good search potential
6. Comply with AdSense policies (family-friendly, helpful, accurate)

Focus on topics like:
- Budgie care and health
- Training and behavior
- Nutrition and diet
- Housing and environment
- Breeding (if appropriate)
- Common problems and solutions

Return ONLY a numbered list of topics, one per line, without any additional formatting or explanation."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.8,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            topics_text = response.content[0].text
            topics = self._parse_topic_list(topics_text)

            return topics[:count]

        except Exception as e:
            raise Exception(f"Failed to generate topic ideas: {str(e)}")

    def rewrite_weak_post(self, post: Dict[str, Any]) -> Dict[str, Any]:
        """Completely rewrite a weak post to meet quality standards"""

        title = post['title']['rendered']
        current_content = post['content']['rendered']

        prompt = f"""You are rewriting an article for {config.SITE_NAME}, a website about {config.SITE_NICHE}.

Article Title: {title}

Current Content (needs improvement):
{current_content}

Completely rewrite this article to create high-quality, AdSense-compliant content:

Requirements:
- Length: {config.TARGET_CONTENT_LENGTH}-{config.TARGET_CONTENT_LENGTH + 500} words
- Include 5-7 H2 headings with descriptive titles
- Write in a friendly, informative, engaging tone
- Include practical tips, examples, and actionable advice
- Use short paragraphs (3-4 sentences max)
- Proper HTML formatting with h2, h3, p tags
- Family-friendly and helpful
- Factually accurate

For health topics, include this disclaimer at the end:
"**Important:** This information is for educational purposes only. Always consult with a qualified avian veterinarian for specific health concerns about your budgie."

Return ONLY the complete rewritten HTML content without any markdown formatting or code blocks."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            new_content = response.content[0].text
            clean_content = self._clean_generated_content(new_content)

            return {
                'title': title,
                'content': clean_content,
                'word_count': count_words(clean_content),
                'type': 'complete_rewrite'
            }

        except Exception as e:
            raise Exception(f"Failed to rewrite post: {str(e)}")

    def generate_introduction(self, title: str, content: str) -> str:
        """Generate an engaging introduction for an article"""

        prompt = f"""Write an engaging, SEO-friendly introduction (2-3 paragraphs) for this article:

Title: {title}

Main Content Preview:
{content[:500]}...

The introduction should:
- Hook the reader immediately
- Clearly state what the article covers
- Include the main keyword naturally
- Be 100-150 words
- Use a friendly, conversational tone

Return ONLY the introduction text in HTML paragraph tags."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                temperature=0.7,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return response.content[0].text

        except Exception as e:
            return f"<p>Welcome to our guide on {title}.</p>"

    def generate_conclusion(self, title: str, content: str) -> str:
        """Generate a conclusion with call-to-action"""

        prompt = f"""Write a conclusion (2 paragraphs) for this article:

Title: {title}

Content Summary:
{content[:500]}...

The conclusion should:
- Summarize key takeaways
- Include a call-to-action (explore more articles, leave comments, share experiences)
- Be encouraging and positive
- Be 80-120 words

Return ONLY the conclusion text in HTML paragraph tags."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=400,
                temperature=0.7,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return response.content[0].text

        except Exception as e:
            return f"<p>We hope this guide helps you with {title.lower()}. Feel free to explore our other articles for more budgie care tips!</p>"

    def _extract_meta_description(self, content: str) -> str:
        """Extract meta description from generated content"""
        # Look for meta description markers
        import re
        match = re.search(r'Meta Description:?\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""

    def _extract_keywords(self, content: str) -> List[str]:
        """Extract keywords from generated content"""
        import re
        match = re.search(r'Keywords:?\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        if match:
            keywords_text = match.group(1).strip()
            return [k.strip() for k in keywords_text.split(',')]
        return []

    def _clean_generated_content(self, content: str) -> str:
        """Clean generated content by removing metadata and formatting artifacts"""
        import re

        # Remove meta description and keywords if present
        content = re.sub(r'Meta Description:?\s*.+?(?:\n|$)', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Keywords:?\s*.+?(?:\n|$)', '', content, flags=re.IGNORECASE)

        # Remove markdown code block markers if present
        content = re.sub(r'```html\s*', '', content)
        content = re.sub(r'```\s*', '', content)

        # Clean up excessive whitespace
        content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)

        return content.strip()

    def _parse_topic_list(self, topics_text: str) -> List[str]:
        """Parse topic list from generated text"""
        import re

        # Split by newlines
        lines = topics_text.strip().split('\n')

        topics = []
        for line in lines:
            # Remove numbering and clean up
            line = re.sub(r'^\d+[\.\)]\s*', '', line.strip())
            line = re.sub(r'^[-*]\s*', '', line.strip())

            if line and len(line) > 10:
                topics.append(line)

        return topics
