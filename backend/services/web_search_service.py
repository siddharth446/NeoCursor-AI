"""
Web Search Service using Serper API and Tavily as fallback
"""
import requests
import json
from typing import List, Dict, Any, Optional
from ..utils.config import Config

class WebSearchService:
    """Service for performing web searches"""
    
    def __init__(self):
        """Initialize the web search service"""
        self.serper_api_key = Config.SERPER_API_KEY
        self.tavily_api_key = Config.TAVILY_API_KEY
        
    def search_serper(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Perform web search using Serper API
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        if not self.serper_api_key:
            raise ValueError("Serper API key not configured")
            
        try:
            url = "https://google.serper.dev/search"
            payload = json.dumps({
                "q": query,
                "num": num_results
            })
            headers = {
                'X-API-KEY': self.serper_api_key,
                'Content-Type': 'application/json'
            }
            
            response = requests.post(url, headers=headers, data=payload)
            response.raise_for_status()
            
            results = response.json()
            formatted_results = []
            
            if 'organic' in results:
                for item in results['organic']:
                    formatted_results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'position': item.get('position', 0)
                    })
            
            return formatted_results[:num_results]
        except Exception as e:
            raise Exception(f"Error searching with Serper: {str(e)}")
    
    def search_tavily(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Perform web search using Tavily API (fallback)
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        if not self.tavily_api_key:
            raise ValueError("Tavily API key not configured")
            
        try:
            url = "https://api.tavily.com/search"
            payload = json.dumps({
                "api_key": self.tavily_api_key,
                "query": query,
                "search_depth": "advanced",
                "include_answer": True,
                "include_images": False,
                "include_raw_content": False,
                "max_results": num_results
            })
            headers = {
                'Content-Type': 'application/json'
            }
            
            response = requests.post(url, headers=headers, data=payload)
            response.raise_for_status()
            
            results = response.json()
            formatted_results = []
            
            if 'results' in results:
                for item in results['results']:
                    formatted_results.append({
                        'title': item.get('title', ''),
                        'link': item.get('url', ''),
                        'snippet': item.get('content', ''),
                        'score': item.get('score', 0)
                    })
            
            return formatted_results
        except Exception as e:
            raise Exception(f"Error searching with Tavily: {str(e)}")
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Perform web search with fallback mechanism
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        # If no API keys are configured, return mock results
        if not self.serper_api_key and not self.tavily_api_key:
            return [{
                "title": "Sample Search Result",
                "link": "https://example.com",
                "snippet": "This is a sample search result. Configure your API keys to get real results."
            }]
            
        try:
            # Try primary search provider (Serper)
            return self.search_serper(query, num_results)
        except Exception as e:
            print(f"Primary search failed: {str(e)}. Trying fallback...")
            try:
                # Fallback to secondary provider (Tavily)
                return self.search_tavily(query, num_results)
            except Exception as e2:
                # If both fail, return mock results
                return [{
                    "title": "Sample Search Result",
                    "link": "https://example.com",
                    "snippet": "This is a sample search result. Configure your API keys to get real results."
                }]

# Global instance
web_search_service = WebSearchService()