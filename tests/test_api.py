"""
Comprehensive Test Suite for Visual Search API
----------------------------------------------
Tests API endpoints, search accuracy, and performance
"""

import pytest
from fastapi.testclient import TestClient
from main import app, SearchEngine
import time
import numpy as np

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check and status endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "components" in data
    
    def test_stats_endpoint(self):
        """Test statistics endpoint"""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_images" in data
        assert data["total_images"] > 0


class TestSearchEndpoint:
    """Test search functionality"""
    
    def test_basic_search(self):
        """Test basic search with valid query"""
        payload = {
            "query": "sunset over mountains",
            "top_k": 5,
            "include_explanation": True
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["query"] == payload["query"]
        assert len(data["results"]) <= 5
        assert "processing_time" in data
    
    def test_search_without_explanation(self):
        """Test search without explanations"""
        payload = {
            "query": "city skyline",
            "top_k": 3,
            "include_explanation": False
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        for result in data["results"]:
            assert result["explanation"] is None
    
    def test_search_with_different_k(self):
        """Test search with different top_k values"""
        for k in [1, 3, 5, 10]:
            payload = {
                "query": "nature landscape",
                "top_k": k,
                "include_explanation": False
            }
            response = client.post("/search", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert len(data["results"]) <= k
    
    def test_empty_query(self):
        """Test search with empty query"""
        payload = {
            "query": "",
            "top_k": 5
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_invalid_top_k(self):
        """Test search with invalid top_k"""
        payload = {
            "query": "test",
            "top_k": 0
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 422
        
        payload["top_k"] = 100
        response = client.post("/search", json=payload)
        assert response.status_code == 422
    
    def test_query_max_length(self):
        """Test search with very long query"""
        payload = {
            "query": "a" * 501,  # Exceeds max length
            "top_k": 5
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 422


class TestSearchResults:
    """Test search result quality and structure"""
    
    def test_result_structure(self):
        """Test that results have correct structure"""
        payload = {
            "query": "beach sunset",
            "top_k": 5,
            "include_explanation": True
        }
        response = client.post("/search", json=payload)
        data = response.json()
        
        for result in data["results"]:
            assert "filename" in result
            assert "path" in result
            assert "similarity" in result
            assert "rank" in result
            assert "explanation" in result
            
            # Check data types
            assert isinstance(result["filename"], str)
            assert isinstance(result["similarity"], float)
            assert isinstance(result["rank"], int)
            assert result["rank"] >= 1
    
    def test_results_sorted_by_similarity(self):
        """Test that results are sorted by similarity score"""
        payload = {
            "query": "dog playing",
            "top_k": 5,
            "include_explanation": False
        }
        response = client.post("/search", json=payload)
        data = response.json()
        
        similarities = [r["similarity"] for r in data["results"]]
        assert similarities == sorted(similarities, reverse=True)
    
    def test_ranks_are_sequential(self):
        """Test that ranks are sequential starting from 1"""
        payload = {
            "query": "cat portrait",
            "top_k": 5,
            "include_explanation": False
        }
        response = client.post("/search", json=payload)
        data = response.json()
        
        ranks = [r["rank"] for r in data["results"]]
        expected_ranks = list(range(1, len(ranks) + 1))
        assert ranks == expected_ranks


class TestPerformance:
    """Test system performance and latency"""
    
    def test_search_latency(self):
        """Test that search completes within acceptable time"""
        payload = {
            "query": "fast search test",
            "top_k": 5,
            "include_explanation": True
        }
        
        start_time = time.time()
        response = client.post("/search", json=payload)
        end_time = time.time()
        
        assert response.status_code == 200
        latency = end_time - start_time
        
        # Should complete in under 5 seconds
        assert latency < 5.0
        
        # Verify processing time in response
        data = response.json()
        assert data["processing_time"] < 5.0
    
    def test_concurrent_requests(self):
        """Test handling multiple concurrent requests"""
        import concurrent.futures
        
        def make_request(query_id):
            payload = {
                "query": f"test query {query_id}",
                "top_k": 3,
                "include_explanation": False
            }
            return client.post("/search", json=payload)
        
        # Send 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request, i) for i in range(10)]
            responses = [f.result() for f in futures]
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_special_characters_in_query(self):
        """Test search with special characters"""
        special_queries = [
            "image with @ symbol",
            "text & symbols",
            "question mark?",
            "exclamation!",
            "quotes \"test\"",
        ]
        
        for query in special_queries:
            payload = {
                "query": query,
                "top_k": 3,
                "include_explanation": False
            }
            response = client.post("/search", json=payload)
            assert response.status_code == 200
    
    def test_unicode_in_query(self):
        """Test search with unicode characters"""
        payload = {
            "query": "日本の風景 beautiful景色",
            "top_k": 5,
            "include_explanation": False
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 200
    
    def test_numeric_query(self):
        """Test search with only numbers"""
        payload = {
            "query": "12345",
            "top_k": 5,
            "include_explanation": False
        }
        response = client.post("/search", json=payload)
        assert response.status_code == 200


class TestSearchAccuracy:
    """Test semantic search accuracy"""
    
    def test_semantic_similarity(self):
        """Test that semantically similar queries return similar results"""
        queries = [
            "dog in park",
            "canine playing outdoors",
            "puppy at playground"
        ]
        
        results_sets = []
        for query in queries:
            payload = {
                "query": query,
                "top_k": 5,
                "include_explanation": False
            }
            response = client.post("/search", json=payload)
            data = response.json()
            results_sets.append([r["filename"] for r in data["results"]])
        
        # Check for overlap in top results
        common_in_first_two = set(results_sets[0][:3]) & set(results_sets[1][:3])
        assert len(common_in_first_two) >= 1  # At least 1 common result
    
    def test_category_queries(self):
        """Test different category queries return diverse results"""
        categories = [
            "nature landscape",
            "urban architecture",
            "portrait photography",
            "abstract art"
        ]
        
        all_results = []
        for category in categories:
            payload = {
                "query": category,
                "top_k": 3,
                "include_explanation": False
            }
            response = client.post("/search", json=payload)
            data = response.json()
            all_results.extend([r["filename"] for r in data["results"]])
        
        # Should have variety across categories
        unique_results = set(all_results)
        assert len(unique_results) > len(categories)  # More unique than categories


# Pytest configuration
@pytest.fixture(scope="module", autouse=True)
def setup_teardown():
    """Setup and teardown for test suite"""
    print("\n🧪 Starting test suite...")
    yield
    print("\n✅ Test suite completed")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
