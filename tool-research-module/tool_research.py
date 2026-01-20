"""
Tool Research Module

This module provides functionality for conducting research using Claude AI
and managing research data in a database.
"""

import os
from anthropic import Anthropic
from dotenv import load_dotenv
from utils.database import DatabaseHelper

# Load environment variables
load_dotenv()


class ToolResearch:
    """Main class for conducting research using Claude AI."""

    def __init__(self, api_key=None):
        """
        Initialize the ToolResearch instance.

        Args:
            api_key (str, optional): Anthropic API key. If not provided,
                                    it will be loaded from environment variables.
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is required")

        self.client = Anthropic(api_key=self.api_key)
        self.db = DatabaseHelper()

    def conduct_research(self, topic, max_tokens=1024):
        """
        Conduct research on a given topic using Claude AI.

        Args:
            topic (str): The research topic or question
            max_tokens (int): Maximum tokens for the response

        Returns:
            dict: Research results including the response and metadata
        """
        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": f"Please provide detailed research on the following topic: {topic}"
                    }
                ]
            )

            result = {
                'topic': topic,
                'response': message.content[0].text,
                'model': message.model,
                'usage': {
                    'input_tokens': message.usage.input_tokens,
                    'output_tokens': message.usage.output_tokens
                }
            }

            # Store research in database
            self.db.save_research(result)

            return result

        except Exception as e:
            raise Exception(f"Research failed: {str(e)}")

    def get_research_history(self, limit=10):
        """
        Retrieve research history from the database.

        Args:
            limit (int): Maximum number of records to retrieve

        Returns:
            list: List of research records
        """
        return self.db.get_recent_research(limit)


def main():
    """Example usage of the ToolResearch module."""
    try:
        researcher = ToolResearch()

        # Example research query
        topic = "What are the best practices for SEO optimization in 2025?"
        print(f"Researching: {topic}\n")

        result = researcher.conduct_research(topic)

        print(f"Model: {result['model']}")
        print(f"Tokens used: {result['usage']['input_tokens']} in, {result['usage']['output_tokens']} out")
        print(f"\nResearch Results:\n{result['response']}")

    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
