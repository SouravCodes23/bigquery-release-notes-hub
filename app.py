import os
import re
import time
import html
import logging
import requests
import xml.etree.ElementTree as ET
from flask import Flask, jsonify, render_template, request

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Cache configuration
FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
CACHE_DURATION_SECS = 900  # 15 minutes
feed_cache = {
    "data": None,
    "last_fetched": 0
}

def extract_plain_text(html_content):
    """
    Strips HTML tags and formatting to extract a clean plain text snippet for tweets.
    """
    if not html_content:
        return ""
    
    # Replace list items with bullet points
    text = re.sub(r'<li>', '• ', html_content)
    text = re.sub(r'</li>', '\n', text)
    
    # Replace line breaks and paragraphs with newlines
    text = re.sub(r'<br\s*/?>', '\n', text)
    text = re.sub(r'</p>', '\n\n', text)
    
    # Strip remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Decode HTML entities (e.g. &amp;, &lt;, &gt;, &quot;)
    text = html.unescape(text)
    
    # Normalize whitespaces and newlines
    text = re.sub(r'\n\s*\n+', '\n\n', text)
    
    return text.strip()

def parse_feed_xml(xml_content):
    """
    Parses the Atom feed XML and extracts release note items.
    """
    root = ET.fromstring(xml_content)
    
    # Atom feeds use XML namespace
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    items = []
    entries = root.findall('atom:entry', ns)
    
    for entry_idx, entry in enumerate(entries):
        date_str = (entry.find('atom:title', ns).text or '').strip()
        updated_str = (entry.find('atom:updated', ns).text or '').strip()
        entry_id = (entry.find('atom:id', ns).text or '').strip()
        
        # Link extraction
        link_elem = entry.find('atom:link', ns)
        link_href = link_elem.attrib.get('href', '').strip() if link_elem is not None else ''
        
        # Content HTML extraction
        content_elem = entry.find('atom:content', ns)
        content_html = content_elem.text if content_elem is not None else ''
        
        if content_html:
            # Clean container formatting if any
            content_html = content_html.strip()
            
            # Split the entry's content by <h3> headers to extract individual notes
            parts = content_html.split('<h3>')
            item_idx = 0
            
            for part in parts:
                if not part.strip():
                    continue
                
                # Expected structure: "Type</h3>\nHTML_CONTENT"
                if '</h3>' in part:
                    type_str, body_html = part.split('</h3>', 1)
                    type_str = type_str.strip()
                    body_html = body_html.strip()
                else:
                    type_str = 'Update'
                    body_html = part.strip()
                
                # Make type_str clean (e.g., Feature, Deprecation, Announcement)
                # Sometimes GCP feed headings might contain extra text, let's keep it clean
                type_str = type_str.capitalize()
                
                # Generate unique ID for the child note
                item_id = f"{entry_id}_{item_idx}"
                item_idx += 1
                
                items.append({
                    'id': item_id,
                    'date': date_str,
                    'updated': updated_str,
                    'link': link_href,
                    'type': type_str,
                    'content_html': body_html,
                    'plain_text': extract_plain_text(body_html)
                })
        else:
            # Fallback if content element is empty
            items.append({
                'id': f"{entry_id}_0",
                'date': date_str,
                'updated': updated_str,
                'link': link_href,
                'type': 'Update',
                'content_html': '<p>No details provided.</p>',
                'plain_text': 'No details provided.'
            })
            
    return items

def get_release_notes(force_refresh=False):
    """
    Fetches the release notes with caching logic.
    """
    current_time = time.time()
    
    # Return cached data if valid and refresh not forced
    if not force_refresh and feed_cache["data"] is not None:
        if current_time - feed_cache["last_fetched"] < CACHE_DURATION_SECS:
            logger.info("Returning cached release notes data.")
            return feed_cache["data"], False
            
    logger.info("Fetching fresh release notes from Google Cloud Feed...")
    response = requests.get(FEED_URL, timeout=15)
    response.raise_for_status()
    
    items = parse_feed_xml(response.content)
    
    # Update cache
    feed_cache["data"] = items
    feed_cache["last_fetched"] = current_time
    
    return items, True

@app.route('/')
def index():
    """
    Renders the main page.
    """
    return render_template('index.html')

@app.route('/api/release-notes')
def api_release_notes():
    """
    API endpoint that returns release notes in JSON format.
    Supports a ?force=true query parameter to bypass the cache.
    """
    force = request.args.get('force', 'false').lower() == 'true'
    try:
        notes, was_fetched = get_release_notes(force_refresh=force)
        return jsonify({
            'success': True,
            'count': len(notes),
            'notes': notes,
            'cached': not was_fetched,
            'last_updated': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(feed_cache["last_fetched"]))
        })
    except Exception as e:
        logger.exception("Failed to fetch release notes:")
        # If fetch fails but cache has old data, let's return it with a warning
        if feed_cache["data"] is not None:
            return jsonify({
                'success': True,
                'count': len(feed_cache["data"]),
                'notes': feed_cache["data"],
                'cached': True,
                'warning': f"Failed to refresh feed. Showing cached data from {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(feed_cache['last_fetched']))}.",
                'error_detail': str(e)
            })
        
        return jsonify({
            'success': False,
            'error': 'Failed to fetch release notes from Google Cloud feed.',
            'error_detail': str(e)
        }), 500

if __name__ == '__main__':
    # Run application locally
    app.run(host='127.0.0.1', port=5000, debug=True)
