# 🌐 Smart Web Analyzer

An intelligent web scraping and content analysis application powered by LangChain, Ollama, and Bright Data's Model Context Protocol (MCP).

## Features

✨ **Smart Web Scraping**
- Supports multiple website types (LinkedIn, Twitter/X, GitHub, News, Blogs, and general web pages)
- Automatic URL type detection with custom handling for each platform
- Caching for improved performance on repeated URLs

🧠 **AI-Powered Analysis**
- Multiple analysis modes: Summary, Key Points, Analysis, and Custom Queries
- Uses Gemma3 LLM via Ollama for intelligent content understanding
- Context-aware prompts based on content type

📊 **Content Metrics & Visualization**
- Word count and frequency analysis
- Sentence and paragraph analysis
- Reading time estimation
- Interactive visualizations with Plotly

💡 **Smart Suggestions**
- Platform-specific prompt suggestions
- Quick-access buttons for common queries
- Context-aware recommendations

📈 **Query History**
- Track recent queries and interactions
- Historical data storage (last 50 entries)
- Quick statistics dashboard

## Architecture

The application uses the following components:

```
Streamlit UI
    ↓
Enhanced Web Analyzer Engine
    ↓
LangChain + Ollama (Gemma3 LLM)
    ↓
Bright Data MCP
    ├─ URL Scraper
    ├─ LinkedIn Scraper
    ├─ Twitter/X Scraper
    └─ Other Platform-Specific Scrapers
```

## Installation

### Prerequisites

- Python 3.8+
- Ollama with Gemma3 model
- Node.js (for Bright Data MCP integration)
- Bright Data API key

### Setup

1. **Clone or download the project**

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   BRD_API_KEY=your_bright_data_api_key
   OLLAMA_MODEL=gemma3
   ```

4. **Ensure Ollama is running**
   ```bash
   ollama run gemma3
   ```

## Usage

Run the Streamlit application:

```bash
streamlit run mcp_app.py
```

The application will open in your browser at `http://localhost:8501`.

### How to Use

1. **Enable URL Context** (optional)
   - Check the "Use URL Context" option in the sidebar
   - Enter any URL you want to analyze

2. **Choose Analysis Type**
   - **Summary**: Get a concise overview
   - **Key Points**: Extract the most important information
   - **Analysis**: Get detailed insights
   - **Questions**: Generate insightful questions
   - **Custom**: Use your own prompt

3. **Enter Your Question**
   - Use smart suggestion buttons for quick prompts
   - Or type your custom question

4. **View Results**
   - Get AI-powered responses
   - See content metrics and word frequency charts
   - Track analysis history in the sidebar

## Key Functions

### `analyze_text_metrics(text)`
Analyzes text and returns metrics including:
- Word, sentence, and paragraph counts
- Average words per sentence
- Top 10 most frequent words
- Estimated reading time

### `detect_url_type(url)`
Identifies the URL type and returns an appropriate emoji and description:
- Twitter/X posts 🐦
- LinkedIn profiles 💼
- GitHub repositories 🐙
- News/Blog articles 📰
- YouTube videos 📺
- Wikipedia articles 📚

### `get_smart_suggestions(url, content)`
Generates platform-specific prompt suggestions based on the URL and content type.

### `enhanced_handle_prompt(tools, is_url, url, user_prompt, analysis_type)`
Main processing function that:
1. Scrapes URL content (if applicable)
2. Creates context-aware prompts
3. Invokes the LLM
4. Calculates metrics
5. Saves to history

## Dependencies

### Core Framework
- **streamlit** (1.40.0) - Web UI framework
- **langchain** (0.3.4) - LLM orchestration
- **langchain-ollama** (0.2.1) - Ollama integration
- **langchain-mcp-adapters** (0.1.3) - MCP support

### Data & Visualization
- **pandas** (2.2.3) - Data manipulation
- **plotly** (5.24.1) - Interactive charts

### Utilities
- **aiohttp** (3.10.10) - Async HTTP
- **requests** (2.32.3) - HTTP requests
- **nltk** (3.9.1) - NLP tools
- **pyyaml** (6.0.2) - YAML parsing

## Configuration

The application can be customized by modifying:

- **LLM Model**: Change the model in `initialize_llm()` function
- **Page Layout**: Modify `st.set_page_config()` parameters
- **CSS Styling**: Update the custom CSS in the style section
- **History Size**: Adjust the history limit in `save_to_history()`
- **Suggestion Prompts**: Modify `get_smart_suggestions()` for different platforms

## Troubleshooting

### Issue: "BRD_API_KEY not found"
- Ensure `.env` file exists in the project root
- Verify the API key is correctly set

### Issue: "Ollama model not found"
- Run `ollama run gemma3` to download the model
- Ensure Ollama service is running

### Issue: Slow performance
- Check your internet connection for web scraping
- Ensure Ollama has sufficient resources
- Try using smaller content pieces

## File Structure

```
mcp_project/
├── mcp_app.py          # Main application file
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
└── README.md          # This file
```

## Future Enhancements

- [ ] Support for PDF and document analysis
- [ ] Multi-language support
- [ ] Advanced NLP features (entity extraction, sentiment analysis)
- [ ] Database storage for query history
- [ ] API endpoint for programmatic access
- [ ] Advanced filtering and search capabilities
- [ ] Export analysis results to various formats

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please create an issue in the project repository or contact the maintainer.

---

**Built with ❤️ using Streamlit, LangChain, and Bright Data MCP**
