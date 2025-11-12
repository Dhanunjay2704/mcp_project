



# enhanced_mcp_app.py
from langchain_mcp_adapters.client import MultiServerMCPClient
import os
import asyncio
from langchain_ollama import OllamaLLM
import streamlit as st
import time
import json
from datetime import datetime
import re
from urllib.parse import urlparse
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import pandas as pd
from dotenv import load_dotenv
import os


load_dotenv()

######################################
# settings
######################################

# Configure page
st.set_page_config(
    page_title="🌐 Smart Web Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
        border-left: 4px solid #28a745;
    }
    .scraped-content {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #dee2e6;
        max-height: 300px;
        overflow-y: auto;
        font-family: monospace;
        font-size: 0.9em;
    }
    .analysis-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize LLM
@st.cache_resource
def initialize_llm():
    return OllamaLLM(model="gemma3")

llm = initialize_llm()

# Bright Data API Key
BRD_API_KEY = os.getenv("BRD_API_KEY")

if not BRD_API_KEY:
    raise ValueError("❌ BRD_API_KEY not found in .env file")

# Setup Bright Data MCP client
@st.cache_resource
def initialize_mcp():
    return MultiServerMCPClient({
        "brd_mcp": {
            "command": "node",
            "args": ["../.npm/_npx/a50edfa03303c0a4/node_modules/@brightdata/mcp/server.js"],
            "transport": "stdio",
            "env": {
                "API_TOKEN": BRD_API_KEY,
                "WEB_UNLOCKER_ZONE": "unlocker_mcp"
            }
        }
    })

mcp = initialize_mcp()

######################################
# Enhanced Functions
######################################

async def mcp_tools():
    """Fetch and display available tools from MCP"""
    tools = await mcp.get_tools()
    return tools

def analyze_text_metrics(text):
    """Analyze text and return interesting metrics"""
    if not text:
        return {}
    
    words = text.split()
    sentences = text.split('.')
    paragraphs = text.split('\n\n')
    
    # Word frequency analysis
    word_freq = Counter([word.lower().strip('.,!?;:"()[]{}') for word in words if len(word) > 3])
    
    return {
        'word_count': len(words),
        'sentence_count': len([s for s in sentences if s.strip()]),
        'paragraph_count': len([p for p in paragraphs if p.strip()]),
        'avg_words_per_sentence': len(words) / max(len([s for s in sentences if s.strip()]), 1),
        'top_words': word_freq.most_common(10),
        'reading_time': len(words) / 15000
    }

def detect_url_type(url):
    """Detect the type of URL and return appropriate icon and description"""
    url_lower = url.lower()
    
    if 'x.com' in url_lower or 'twitter.com' in url_lower:
        return "🐦", "Twitter/X Post"
    elif 'linkedin.com' in url_lower:
        return "💼", "LinkedIn Profile"
    elif 'github.com' in url_lower:
        return "🐙", "GitHub Repository"
    elif 'news' in url_lower or 'blog' in url_lower:
        return "📰", "News/Blog Article"
    elif 'youtube.com' in url_lower or 'youtu.be' in url_lower:
        return "📺", "YouTube Video"
    elif 'wikipedia.org' in url_lower:
        return "📚", "Wikipedia Article"
    else:
        return "🌐", "Web Page"

def save_to_history(url, prompt, response, metrics):
    """Save interaction to history"""
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    entry = {
        'timestamp': datetime.now().isoformat(),
        'url': url,
        'prompt': prompt,
        'response': response,
        'metrics': metrics
    }
    
    st.session_state.history.append(entry)
    
    # Keep only last 50 entries
    if len(st.session_state.history) > 50:
        st.session_state.history = st.session_state.history[-50:]

def get_smart_suggestions(url, content):
    """Generate smart suggestions based on URL and content"""
    url_lower = url.lower() if url else ""
    suggestions = []
    
    if 'linkedin.com' in url_lower:
        suggestions = [
            "What are this person's key skills and experience?",
            "Summarize their career progression",
            "What companies have they worked for?",
            "What is their educational background?"
        ]
    elif 'x.com' in url_lower or 'twitter.com' in url_lower:
        suggestions = [
            "What is the main topic of this post?",
            "Analyze the sentiment of this tweet",
            "What are the key hashtags mentioned?",
            "Summarize the discussion in the comments"
        ]
    elif 'github.com' in url_lower:
        suggestions = [
            "What is this repository about?",
            "What programming languages are used?",
            "How can I contribute to this project?",
            "What are the main features?"
        ]
    elif 'news' in url_lower or 'blog' in url_lower:
        suggestions = [
            "Summarize the main points of this article",
            "What are the key facts presented?",
            "What is the author's opinion?",
            "Are there any supporting statistics?"
        ]
    else:
        suggestions = [
            "Summarize the main content of this page",
            "What are the key points?",
            "Extract important information",
            "What is this page about?"
        ]
    
    return suggestions

async def enhanced_handle_prompt(tools, is_url, url, user_prompt, analysis_type):
    """Enhanced version of handle_prompt with more features"""
    start_time = time.time()
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        if is_url:
            status_text.text("🔍 Analyzing URL...")
            progress_bar.progress(20)
            
            # Check if URL has changed
            if url == st.session_state.get('last_url'):
                result = st.session_state.last_result
                status_text.text("📋 Using cached data...")
            else:
                status_text.text("🕷️ Scraping content...")
                progress_bar.progress(40)
                
                # Choose appropriate scraper
                if url.startswith("https://x.com/"):
                    scraper = tools[16]
                elif url.startswith("https://www.linkedin.com/in/"):
                    scraper = tools[6]
                else:
                    scraper = tools[1]
                
                result = await scraper.ainvoke({"url": url})
                st.session_state.last_url = url
                st.session_state.last_result = result
            
            progress_bar.progress(60)
            status_text.text("🧠 Processing with AI...")
            
            # Create enhanced prompt based on analysis type
            if analysis_type == "Summary":
                system_prompt = "You are a skilled summarizer. Provide a concise but comprehensive summary of the following content:"
            elif analysis_type == "Key Points":
                system_prompt = "You are an expert at extracting key information. List the most important points from the following content:"
            elif analysis_type == "Analysis":
                system_prompt = "You are an analytical expert. Provide a detailed analysis of the following content:"
            elif analysis_type == "Questions":
                system_prompt = "You are a question generator. Create insightful questions based on the following content:"
            else:
                system_prompt = "You are a helpful assistant. Answer the following question based on the provided content:"
            
            full_prompt = f"{system_prompt}\n\nContent:\n{result.strip()}\n\nUser Question: {user_prompt}"
            
        else:
            status_text.text("🧠 Processing with AI...")
            progress_bar.progress(60)
            full_prompt = user_prompt
            result = None
        
        progress_bar.progress(80)
        response = llm.invoke(full_prompt)
        
        progress_bar.progress(100)
        status_text.text("✅ Complete!")
        
        # Clean up progress indicators
        time.sleep(0.5)
        progress_bar.empty()
        status_text.empty()
        
        processing_time = time.time() - start_time
        
        # Analyze scraped content if available
        metrics = {}
        if result:
            metrics = analyze_text_metrics(result)
            metrics['processing_time'] = processing_time
            metrics['url_type'] = detect_url_type(url) if url else None
        
        # Save to history
        save_to_history(url, user_prompt, response, metrics)
        
        return response, result, metrics
        
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"Error: {str(e)}")
        return None, None, {}

######################################
# Streamlit UI
######################################

# Header
st.markdown('<div class="main-header"><h1>🌐 Smart Web Analyzer</h1></div>', unsafe_allow_html=True)

# Initialize session state
if "last_url" not in st.session_state:
    st.session_state.last_url = None
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "history" not in st.session_state:
    st.session_state.history = []
if "current_prompt" not in st.session_state:
    st.session_state.current_prompt = ""

# Load tools
with st.spinner("🔧 Loading tools..."):
    tools = asyncio.run(mcp_tools())

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # URL Section
    is_url = st.checkbox("🔗 Use URL Context", value=True)
    
    if is_url:
        url = st.text_input(
            "Enter URL:", 
            placeholder="https://example.com",
            help="Enter any web URL to analyze"
        )
        
        if url:
            icon, url_type = detect_url_type(url)
            st.info(f"{icon} Detected: {url_type}")
    else:
        url = None
    
    # Analysis Type
    analysis_type = st.selectbox(
        "📊 Analysis Type",
        ["Custom", "Summary", "Key Points", "Analysis", "Questions"],
        help="Choose how you want to analyze the content"
    )
    
    st.divider()
    
    # Quick Stats
    if st.session_state.history:
        st.subheader("📈 Quick Stats")
        st.metric("Total Queries", len(st.session_state.history))
        st.metric("URLs Analyzed", len(set(h['url'] for h in st.session_state.history if h['url'])))
    
    # Model Info
    st.subheader("🤖 Model Info")
    st.info("Using: Gemma3 via Ollama")

# Main Content Area
col1, col2 = st.columns([2, 1])

with col1:
    # Initialize suggestion state
    if 'current_prompt' not in st.session_state:
        st.session_state.current_prompt = ""
    
    # Smart Suggestions
    if is_url and url:
        st.subheader("💡 Smart Suggestions")
        suggestions = get_smart_suggestions(url, st.session_state.last_result)
        
        cols = st.columns(2)
        for i, suggestion in enumerate(suggestions[:4]):
            with cols[i % 2]:
                if st.button(f"💭 {suggestion}", key=f"suggestion_{i}"):
                    st.session_state.current_prompt = suggestion
                    st.rerun()
    
    # Main Input
    user_prompt = st.text_area(
        "🎯 Enter your question or prompt:",
        value=st.session_state.current_prompt,
        height=100,
        placeholder="What would you like to know about this content?",
        key="user_prompt_input"
    )
    
    # Update session state when user types
    if user_prompt != st.session_state.current_prompt:
        st.session_state.current_prompt = user_prompt
    
    # Submit Button
    col_submit, col_clear = st.columns([1, 1])
    with col_submit:
        submit = st.button("🚀 Analyze", type="primary", use_container_width=True)
    with col_clear:
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.last_url = None
            st.session_state.last_result = None
            st.session_state.current_prompt = ""
            st.rerun()

with col2:
    # Recent History
    st.subheader("🕒 Recent History")
    if st.session_state.history:
        for i, entry in enumerate(reversed(st.session_state.history[-5:])):
            with st.expander(f"Query {len(st.session_state.history) - i}"):
                st.write(f"**URL:** {entry['url'] or 'No URL'}")
                st.write(f"**Prompt:** {entry['prompt'][:100]}...")
                st.write(f"**Time:** {entry['timestamp'][:19]}")
    else:
        st.info("No history yet. Make your first query!")

# Handle Submit
if submit:
    if not user_prompt:
        st.warning("⚠️ Please enter a question or prompt.")
    elif is_url and not url:
        st.warning("⚠️ Please enter a URL or uncheck the URL option.")
    else:
        # Clear the current prompt after successful submission
        st.session_state.current_prompt = ""
        
        # Main processing
        response, scraped_content, metrics = asyncio.run(
            enhanced_handle_prompt(tools, is_url, url, user_prompt, analysis_type)
        )
        
        if response:
            # Display Results
            st.subheader("📝 Response")
            st.markdown(f'<div class="chat-message">{response}</div>', unsafe_allow_html=True)
            
            # Show metrics if available
            if metrics:
                st.subheader("📊 Content Analysis")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Words", metrics.get('word_count', 0))
                with col2:
                    st.metric("Sentences", metrics.get('sentence_count', 0))
                with col3:
                    st.metric("Paragraphs", metrics.get('paragraph_count', 0))
                with col4:
                    st.metric("Reading Time", f"{metrics.get('reading_time', 0):.1f} min")
                
                # Word frequency chart
                if metrics.get('top_words'):
                    st.subheader("🔤 Top Words")
                    words_df = pd.DataFrame(metrics['top_words'], columns=['Word', 'Frequency'])
                    
                    fig = px.bar(
                        words_df, 
                        x='Word', 
                        y='Frequency',
                        title="Most Frequent Words",
                        color='Frequency',
                        color_continuous_scale='viridis'
                    )
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
            
            # Show scraped content (collapsible)
            
# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
        🌟 Enhanced Web Analyzer | Built with Streamlit & LangChain | 
        <a href='https://github.com' target='_blank'>View on GitHub</a>
    </div>
    """, 
    unsafe_allow_html=True
)












