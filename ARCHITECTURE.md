# Architecture Documentation

## System Overview

The WordPress AdSense Optimization Agent is a modular, autonomous system designed to improve WordPress sites for Google AdSense approval through content analysis, creation, and optimization.

## Core Components

### 1. WordPress REST API Client (`wordpress_client.py`)

**Purpose**: Interface with WordPress REST API

**Key Methods**:
- `get_posts()`: Retrieve all published posts
- `create_post()`: Create new posts
- `update_post()`: Update existing posts
- `get_pages()`: Retrieve all pages
- `create_page()`: Create new pages
- `upload_media()`: Upload images
- `get_categories()`, `get_tags()`: Taxonomy management

**Features**:
- Automatic retry logic with exponential backoff
- Session management for efficient API calls
- Media handling (upload from URL or file)
- Error handling and validation

### 2. Content Analyzer (`agents/content_analyzer.py`)

**Purpose**: Phase 1 - Audit & Analysis

**Functionality**:
- Analyzes all posts for:
  - Word count (flags posts < 1500 words)
  - Readability scores (Flesch Reading Ease, Grade Level)
  - SEO quality (headings, internal links, images)
  - Sentence complexity
  - AdSense compliance
- Checks site structure for required pages
- Generates AdSense readiness score (0-100)
- Prioritizes issues by severity (critical/medium)

**Output**: Comprehensive audit report with actionable insights

### 3. Page Generator (`agents/page_generator.py`)

**Purpose**: Phase 2 - Fix Critical Issues

**Functionality**:
- Creates essential pages required for AdSense:
  - About Us
  - Contact
  - Privacy Policy
  - Terms of Service
  - Disclaimer
- Uses professional templates with proper legal language
- Automatically customizes content with site name and details
- Provides navigation improvement recommendations

**Output**: Created pages published to WordPress

### 4. Content Generator (`agents/content_generator.py`)

**Purpose**: Phase 3 - Content Creation using Claude API

**Functionality**:
- Generates high-quality articles (1500-2500 words)
- Creates topic ideas based on content gaps
- Improves weak existing posts
- Rewrites low-quality content
- Ensures AdSense compliance in all content
- Adds proper disclaimers for health/medical topics
- Generates SEO-friendly meta descriptions

**AI Prompt Engineering**:
- Clear requirements for length, tone, and structure
- AdSense compliance guidelines built into prompts
- Context-aware (considers existing site content)
- Iterative improvement based on identified issues

**Output**: Original, SEO-optimized articles

### 5. Image Fetcher (`agents/image_fetcher.py`)

**Purpose**: Fetch and integrate images from Unsplash

**Functionality**:
- Searches Unsplash for relevant images
- Downloads and uploads to WordPress media library
- Adds proper attribution (required by Unsplash API)
- Optimizes alt text for SEO
- Intelligently inserts images into content
- Sets featured images for posts
- Handles API rate limits

**Output**: Images integrated into WordPress posts

### 6. SEO Optimizer (`agents/seo_optimizer.py`)

**Purpose**: Search engine optimization and internal linking

**Functionality**:
- Optimizes heading structure (H1, H2, H3)
- Improves image alt tags and titles
- Adds internal links automatically
- Builds keyword map across all content
- Updates existing posts with links to new content
- Generates meta descriptions
- Adds schema markup (structured data)

**Internal Linking Algorithm**:
1. Builds keyword map from all posts
2. Identifies relevant anchor text opportunities
3. Links to related content automatically
4. Avoids over-optimization
5. Updates old posts when new content is created

**Output**: SEO-optimized content with strategic internal links

### 7. Main Agent Orchestrator (`adsense_agent.py`)

**Purpose**: Coordinates all phases and modules

**Phase Execution**:

**Phase 1: Audit & Analysis**
- Runs content analyzer
- Generates HTML audit report
- Calculates readiness score
- Identifies priority fixes

**Phase 2: Fix Critical Issues**
- Creates missing essential pages
- Improves site structure
- Generates activity report

**Phase 3: Content Creation & Improvement**
- Generates new article topics
- Creates new articles with AI
- Fetches and adds images
- Optimizes for SEO
- Improves weak existing posts
- Updates internal linking

**Phase 4: Automation Setup**
- Provides automation recommendations
- Logs scheduled task setup

**Output**: Comprehensive optimization across all phases

### 8. Utilities

#### Logger (`utils/logger.py`)
- Console and file logging
- Timestamp tracking
- Phase markers
- Error tracking
- Success indicators

#### Reporter (`utils/reporter.py`)
- HTML report generation
- Beautiful, formatted output
- Audit reports with scores
- Activity reports with summaries
- JSON data export

#### Helpers (`utils/helpers.py`)
- Text analysis functions
- Readability calculation
- HTML parsing
- SEO utilities
- Content validation

#### Config (`config.py`)
- Environment variable management
- Configuration validation
- Default settings
- Path management

## Data Flow

```
┌─────────────────┐
│  Configuration  │
│    (.env)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Main Agent     │
│  Orchestrator   │
└────────┬────────┘
         │
    ┌────┴─────────────────────────────────┐
    │                                       │
    ▼                                       ▼
┌─────────────┐                    ┌──────────────┐
│  Phase 1    │                    │  WordPress   │
│  Audit      │◄───────────────────┤  REST API    │
└──────┬──────┘                    │  Client      │
       │                           └──────────────┘
       ▼                                   ▲
┌─────────────┐                           │
│  Phase 2    │                           │
│  Fix Pages  ├───────────────────────────┤
└──────┬──────┘                           │
       │                                   │
       ▼                                   │
┌─────────────┐      ┌──────────────┐    │
│  Phase 3    │      │   Claude     │    │
│  Content    │─────►│   API        │    │
│  Creation   │      └──────────────┘    │
└──────┬──────┘                           │
       │          ┌──────────────┐        │
       │          │  Unsplash    │        │
       │─────────►│  API         │        │
       │          └──────────────┘        │
       │                                   │
       └───────────────────────────────────┤
                                           │
         ┌─────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Reports &      │
│  Logs           │
└─────────────────┘
```

## Design Patterns

### 1. Modular Architecture
- Each phase is independent
- Can run phases individually
- Easy to test and maintain

### 2. Configuration Management
- Environment-based configuration
- Validation at startup
- Centralized config access

### 3. Error Handling
- Try-catch at each level
- Graceful degradation
- Detailed error logging
- User-friendly error messages

### 4. Retry Logic
- Exponential backoff for API calls
- Configurable retry attempts
- Network failure resilience

### 5. Dry Run Mode
- Test without making changes
- Validates configuration
- Shows what would be done

### 6. Comprehensive Logging
- Console output for users
- File logs for debugging
- Phase markers for clarity
- Success/error indicators

## Security Considerations

### 1. Credential Management
- Environment variables only
- Never committed to version control
- .env in .gitignore
- Validation before use

### 2. API Security
- HTTPS only for WordPress
- Secure credential storage
- Application passwords (not main password)
- API key validation

### 3. Content Safety
- AdSense compliance checks
- Forbidden topic filtering
- Family-friendly content only
- No harmful content generation

### 4. WordPress Safety
- Draft status for new posts (manual review)
- Validates before updates
- Respects WordPress permissions
- No destructive operations

## Performance Optimization

### 1. API Rate Limiting
- Built-in delays between requests
- Respects API quotas
- Batch operations where possible
- Configurable request timing

### 2. Caching
- Loads posts once per phase
- Builds keyword maps efficiently
- Reuses connections
- Minimal redundant API calls

### 3. Efficient Processing
- Limits batch sizes (e.g., top 5 weak posts)
- Prioritizes critical issues
- Incremental improvements
- Configurable batch sizes

## Extensibility

### Adding New Features

**1. New Content Analyzer**
```python
# Add to content_analyzer.py
def analyze_new_metric(self, post):
    # Your analysis logic
    return analysis_result
```

**2. New Page Template**
```python
# Add to page_generator.py
def _generate_page_content(self, page_name):
    templates = {
        'Your New Page': "Template content..."
    }
```

**3. New SEO Optimization**
```python
# Add to seo_optimizer.py
def optimize_new_feature(self, content):
    # Your optimization logic
    return optimized_content
```

## Testing Strategy

### 1. Configuration Validation
```bash
python main.py --validate-config
```

### 2. Dry Run Testing
```bash
python main.py --full --dry-run
```

### 3. Phase-by-Phase Testing
```bash
python main.py --audit
python main.py --fix-pages --dry-run
python main.py --content --articles 1 --dry-run
```

### 4. Log Review
- Check `logs/` directory after each run
- Verify no errors
- Confirm expected operations

## Scalability

### Current Limits
- 100 posts per query (WordPress API limit)
- 5 posts improved per run (configurable)
- 1-10 new articles per run (configurable)
- API rate limits (Claude, Unsplash)

### Scaling Strategies
1. Increase batch sizes in config
2. Run multiple times for large sites
3. Use pagination for >100 posts
4. Implement parallel processing for images
5. Add caching layer for repeated operations

## Maintenance

### Regular Tasks
1. Monitor logs for errors
2. Review generated content quality
3. Check API usage and costs
4. Update dependencies regularly
5. Backup WordPress before runs

### Updates
1. Update Python packages: `pip install -r requirements.txt --upgrade`
2. Review changelog for breaking changes
3. Test in dry-run mode first
4. Monitor first production run

## Troubleshooting Architecture

```
Error Occurs
    │
    ├─► Logged to file (logs/)
    ├─► Displayed to user (console)
    ├─► Added to error list (report)
    │
    └─► Execution continues (graceful degradation)
```

## Future Enhancements

Potential improvements:
1. Database caching layer
2. Parallel image processing
3. Advanced plagiarism detection
4. A/B testing for content
5. Analytics integration
6. Email notifications
7. Web dashboard
8. Multi-site support
9. Custom content templates
10. AI model fine-tuning

## Dependencies

### Core
- `anthropic`: Claude API client
- `requests`: HTTP library
- `python-dotenv`: Environment variables
- `beautifulsoup4`: HTML parsing
- `schedule`: Task scheduling

### Content Analysis
- `textstat`: Readability metrics
- `nltk`: Natural language processing

### Utilities
- `python-slugify`: URL-friendly slugs
- `Pillow`: Image processing
- `jinja2`: Template rendering (future)

## Conclusion

This architecture provides:
- ✅ Modular, maintainable code
- ✅ Autonomous operation
- ✅ Comprehensive error handling
- ✅ Extensible design
- ✅ Production-ready reliability
- ✅ Clear separation of concerns
- ✅ Easy testing and debugging

The agent can run completely autonomously after initial setup, continuously improving your WordPress site for AdSense approval.
