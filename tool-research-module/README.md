# Tool Research Module

A Python module for conducting research using Claude AI and managing research data.

## Features

- Conduct research using Anthropic's Claude AI
- Store and retrieve research history
- Database integration for research management
- Easy-to-use API for research queries

## Installation

### Prerequisites

- Python 3.8 or higher
- Anthropic API key

### Setup Instructions

1. **Clone or navigate to the project directory:**
   ```bash
   cd tool-research-module
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Anthropic API key:
   ```
   ANTHROPIC_API_KEY=your_api_key_here
   ```

## Usage

### Basic Example

```python
from tool_research import ToolResearch

# Initialize the research module
researcher = ToolResearch()

# Conduct research
topic = "What are the best practices for SEO optimization?"
result = researcher.conduct_research(topic)

print(f"Research Results:\n{result['response']}")
print(f"Tokens used: {result['usage']['input_tokens']} in, {result['usage']['output_tokens']} out")
```

### Retrieve Research History

```python
from tool_research import ToolResearch

researcher = ToolResearch()

# Get the last 10 research queries
history = researcher.get_research_history(limit=10)

for record in history:
    print(f"Topic: {record['topic']}")
    print(f"Response: {record['response'][:100]}...")
```

### Running the Example

```bash
python tool_research.py
```

## Project Structure

```
tool-research-module/
├── tool_research.py      # Main research module
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── .env.example         # Environment variables template
└── utils/
    └── database.py      # Database helper functions
```

## Configuration

The module uses the following environment variables:

- `ANTHROPIC_API_KEY`: Your Anthropic API key (required)

## API Reference

### ToolResearch Class

#### `__init__(api_key=None)`
Initialize the ToolResearch instance.

**Parameters:**
- `api_key` (str, optional): Anthropic API key. If not provided, loaded from environment variables.

#### `conduct_research(topic, max_tokens=1024)`
Conduct research on a given topic.

**Parameters:**
- `topic` (str): The research topic or question
- `max_tokens` (int): Maximum tokens for the response (default: 1024)

**Returns:**
- `dict`: Research results including response and metadata

#### `get_research_history(limit=10)`
Retrieve research history from the database.

**Parameters:**
- `limit` (int): Maximum number of records to retrieve (default: 10)

**Returns:**
- `list`: List of research records

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please open an issue in the project repository.
