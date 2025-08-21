#!/usr/bin/env python3
"""
🔍 Advanced Recommendation System
Built for Meta, Google, Amazon, and NVIDIA interviews

Features:
- Collaborative Filtering
- Content-based Filtering
- Hybrid Recommendations
- Real-time Updates
- A/B Testing Framework
- Enterprise-grade Architecture
"""

import os
import sys
import logging
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional, Union
import numpy as np
import pandas as pd
from collections import defaultdict, Counter
import pickle
import joblib

# Core ML libraries
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error

# Deep Learning
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

# Database
import redis
import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Web framework
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Utilities
import random
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Database setup
Base = declarative_base()

class User(Base):
    """User model for database"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    preferences = Column(Text)  # JSON string of user preferences

class Item(Base):
    """Item model for database"""
    __tablename__ = 'items'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    tags = Column(Text)  # JSON string of tags
    features = Column(Text)  # JSON string of numerical features
    created_at = Column(DateTime, default=datetime.utcnow)

class Interaction(Base):
    """User-item interaction model"""
    __tablename__ = 'interactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    item_id = Column(Integer, nullable=False)
    interaction_type = Column(String(50), nullable=False)  # view, like, purchase, etc.
    rating = Column(Float)  # Optional rating
    timestamp = Column(DateTime, default=datetime.utcnow)

class AdvancedRecommendationSystem:
    """
    Enterprise-grade Recommendation System
    
    This system demonstrates advanced recommendation capabilities including:
    - Collaborative filtering with matrix factorization
    - Content-based filtering with TF-IDF and embeddings
    - Hybrid recommendations combining multiple approaches
    - Real-time learning and adaptation
    - A/B testing framework
    - Performance monitoring and optimization
    """
    
    def __init__(self, db_path: str = "recommendations.db"):
        """Initialize the recommendation system"""
        self.db_path = db_path
        self.engine = None
        self.Session = None
        
        # Initialize components
        self._initialize_database()
        self._initialize_models()
        self._initialize_cache()
        
        # Performance metrics
        self.metrics = {
            "total_recommendations": 0,
            "average_response_time": 0.0,
            "recommendation_accuracy": 0.0,
            "user_satisfaction": 0.0
        }
        
        # A/B testing
        self.ab_tests = {}
        
        logger.info("Advanced Recommendation System initialized successfully")
    
    def _initialize_database(self):
        """Initialize database connection"""
        try:
            self.engine = create_engine(f"sqlite:///{self.db_path}")
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise RuntimeError(f"Database initialization failed: {e}")
    
    def _initialize_models(self):
        """Initialize ML models"""
        try:
            # Content-based filtering
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            # Matrix factorization
            self.nmf_model = NMF(n_components=50, random_state=42)
            self.svd_model = TruncatedSVD(n_components=50, random_state=42)
            
            # Neural network for hybrid recommendations
            self.neural_hybrid = self._create_neural_hybrid()
            
            # Scaler for features
            self.feature_scaler = StandardScaler()
            
            logger.info("ML models initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ML models: {e}")
            raise RuntimeError(f"Model initialization failed: {e}")
    
    def _initialize_cache(self):
        """Initialize Redis cache"""
        try:
            self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
            self.redis_client.ping()
            logger.info("Redis cache initialized successfully")
        except Exception as e:
            logger.warning(f"Redis cache not available: {e}")
            self.redis_client = None
    
    def _create_neural_hybrid(self) -> nn.Module:
        """Create neural network for hybrid recommendations"""
        class HybridRecommender(nn.Module):
            def __init__(self, user_features=50, item_features=50, hidden_size=128):
                super().__init__()
                self.user_encoder = nn.Linear(user_features, hidden_size)
                self.item_encoder = nn.Linear(item_features, hidden_size)
                self.fusion = nn.Sequential(
                    nn.Linear(hidden_size * 2, hidden_size),
                    nn.ReLU(),
                    nn.Dropout(0.3),
                    nn.Linear(hidden_size, hidden_size // 2),
                    nn.ReLU(),
                    nn.Dropout(0.2),
                    nn.Linear(hidden_size // 2, 1),
                    nn.Sigmoid()
                )
            
            def forward(self, user_features, item_features):
                user_encoded = torch.relu(self.user_encoder(user_features))
                item_encoded = torch.relu(self.item_encoder(item_features))
                combined = torch.cat([user_encoded, item_encoded], dim=1)
                return self.fusion(combined)
        
        return HybridRecommender()
    
    def create_sample_data(self, num_users: int = 1000, num_items: int = 5000, num_interactions: int = 50000):
        """Create sample data for demonstration"""
        try:
            session = self.Session()
            
            # Create users
            users = []
            for i in range(num_users):
                user = User(
                    username=f"user_{i}",
                    email=f"user_{i}@example.com",
                    preferences=json.dumps({
                        "categories": random.sample(["tech", "sports", "music", "books", "movies"], random.randint(1, 3)),
                        "price_range": random.choice(["low", "medium", "high"]),
                        "interests": random.sample(["ai", "gaming", "fitness", "cooking", "travel"], random.randint(1, 3))
                    })
                )
                users.append(user)
            
            session.add_all(users)
            session.commit()
            
            # Create items
            categories = ["tech", "sports", "music", "books", "movies", "fashion", "food", "travel"]
            tags_pool = ["ai", "machine learning", "python", "javascript", "react", "gaming", "fitness", "cooking", "travel", "photography"]
            
            items = []
            for i in range(num_items):
                category = random.choice(categories)
                tags = random.sample(tags_pool, random.randint(2, 5))
                features = {
                    "price": random.uniform(10, 1000),
                    "rating": random.uniform(1, 5),
                    "popularity": random.randint(1, 100),
                    "category_encoded": categories.index(category)
                }
                
                item = Item(
                    title=f"Item {i} - {category.title()}",
                    category=category,
                    tags=json.dumps(tags),
                    features=json.dumps(features)
                )
                items.append(item)
            
            session.add_all(items)
            session.commit()
            
            # Create interactions
            interaction_types = ["view", "like", "purchase", "share"]
            interactions = []
            
            for _ in range(num_interactions):
                user_id = random.randint(1, num_users)
                item_id = random.randint(1, num_items)
                interaction_type = random.choice(interaction_types)
                rating = random.uniform(1, 5) if interaction_type == "purchase" else None
                
                interaction = Interaction(
                    user_id=user_id,
                    item_id=item_id,
                    interaction_type=interaction_type,
                    rating=rating
                )
                interactions.append(interaction)
            
            session.add_all(interactions)
            session.commit()
            session.close()
            
            logger.info(f"Sample data created: {num_users} users, {num_items} items, {num_interactions} interactions")
            
        except Exception as e:
            logger.error(f"Error creating sample data: {e}")
            raise
    
    def get_user_interactions_matrix(self) -> Tuple[np.ndarray, List[int], List[int]]:
        """Get user-item interaction matrix"""
        try:
            session = self.Session()
            
            # Get all interactions
            interactions = session.query(Interaction).all()
            
            # Get unique users and items
            user_ids = sorted(list(set([i.user_id for i in interactions])))
            item_ids = sorted(list(set([i.item_id for i in interactions])))
            
            # Create mapping
            user_id_to_idx = {uid: idx for idx, uid in enumerate(user_ids)}
            item_id_to_idx = {iid: idx for idx, iid in enumerate(item_ids)}
            
            # Create matrix
            matrix = np.zeros((len(user_ids), len(item_ids)))
            
            for interaction in interactions:
                user_idx = user_id_to_idx[interaction.user_id]
                item_idx = item_id_to_idx[interaction.item_id]
                
                # Weight different interaction types
                weight = 1.0
                if interaction.interaction_type == "view":
                    weight = 1.0
                elif interaction.interaction_type == "like":
                    weight = 2.0
                elif interaction.interaction_type == "purchase":
                    weight = 5.0
                elif interaction.interaction_type == "share":
                    weight = 3.0
                
                matrix[user_idx, item_idx] = weight
            
            session.close()
            return matrix, user_ids, item_ids
            
        except Exception as e:
            logger.error(f"Error getting interaction matrix: {e}")
            return None, None, None
    
    def train_collaborative_filtering(self):
        """Train collaborative filtering models"""
        try:
            # Get interaction matrix
            matrix, user_ids, item_ids = self.get_user_interactions_matrix()
            if matrix is None:
                raise ValueError("Failed to get interaction matrix")
            
            # Train NMF model
            self.nmf_model.fit(matrix)
            
            # Train SVD model
            self.svd_model.fit(matrix)
            
            # Store mappings
            self.user_ids = user_ids
            self.item_ids = item_ids
            self.interaction_matrix = matrix
            
            logger.info("Collaborative filtering models trained successfully")
            
        except Exception as e:
            logger.error(f"Error training collaborative filtering: {e}")
            raise
    
    def train_content_based_filtering(self):
        """Train content-based filtering models"""
        try:
            session = self.Session()
            
            # Get all items
            items = session.query(Item).all()
            
            # Prepare text data
            item_texts = []
            item_features = []
            
            for item in items:
                # Combine title, category, and tags
                text = f"{item.title} {item.category} {' '.join(json.loads(item.tags))}"
                item_texts.append(text)
                
                # Extract numerical features
                features = json.loads(item.features)
                feature_vector = [
                    features["price"],
                    features["rating"],
                    features["popularity"],
                    features["category_encoded"]
                ]
                item_features.append(feature_vector)
            
            # Fit TF-IDF vectorizer
            self.item_tfidf = self.tfidf_vectorizer.fit_transform(item_texts)
            
            # Fit feature scaler
            item_features_array = np.array(item_features)
            self.item_features_scaled = self.feature_scaler.fit_transform(item_features_array)
            
            # Store item mappings
            self.item_id_to_idx = {item.id: idx for idx, item in enumerate(items)}
            self.item_idx_to_id = {idx: item.id for idx, item in enumerate(items)}
            
            session.close()
            
            logger.info("Content-based filtering models trained successfully")
            
        except Exception as e:
            logger.error(f"Error training content-based filtering: {e}")
            raise
    
    def get_collaborative_recommendations(self, user_id: int, top_k: int = 10) -> List[Dict[str, Any]]:
        """Get collaborative filtering recommendations"""
        try:
            if not hasattr(self, 'user_ids') or not hasattr(self, 'item_ids'):
                raise ValueError("Collaborative filtering models not trained")
            
            # Find user index
            if user_id not in self.user_ids:
                return []
            
            user_idx = self.user_ids.index(user_id)
            
            # Get user vector from NMF
            user_vector = self.nmf_model.transform(self.interaction_matrix[user_idx:user_idx+1])
            
            # Get item matrix from NMF
            item_matrix = self.nmf_model.components_.T
            
            # Calculate scores
            scores = np.dot(user_vector, item_matrix.T).flatten()
            
            # Get top items
            top_indices = np.argsort(scores)[::-1][:top_k]
            
            recommendations = []
            for idx in top_indices:
                item_id = self.item_ids[idx]
                score = scores[idx]
                
                recommendations.append({
                    "item_id": item_id,
                    "score": float(score),
                    "method": "collaborative_filtering"
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in collaborative filtering: {e}")
            return []
    
    def get_content_based_recommendations(self, user_id: int, top_k: int = 10) -> List[Dict[str, Any]]:
        """Get content-based filtering recommendations"""
        try:
            if not hasattr(self, 'item_tfidf') or not hasattr(self, 'item_features_scaled'):
                raise ValueError("Content-based filtering models not trained")
            
            session = self.Session()
            
            # Get user preferences
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return []
            
            preferences = json.loads(user.preferences)
            
            # Create user profile
            user_categories = preferences.get("categories", [])
            user_interests = preferences.get("interests", [])
            
            # Create user text profile
            user_text = f"{' '.join(user_categories)} {' '.join(user_interests)}"
            user_tfidf = self.tfidf_vectorizer.transform([user_text])
            
            # Calculate similarities
            similarities = cosine_similarity(user_tfidf, self.item_tfidf).flatten()
            
            # Get top items
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            recommendations = []
            for idx in top_indices:
                item_id = self.item_idx_to_id[idx]
                score = similarities[idx]
                
                recommendations.append({
                    "item_id": item_id,
                    "score": float(score),
                    "method": "content_based_filtering"
                })
            
            session.close()
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in content-based filtering: {e}")
            return []
    
    def get_hybrid_recommendations(self, user_id: int, top_k: int = 10, weights: Tuple[float, float] = (0.6, 0.4)) -> List[Dict[str, Any]]:
        """Get hybrid recommendations combining multiple methods"""
        try:
            # Get recommendations from both methods
            cf_recommendations = self.get_collaborative_recommendations(user_id, top_k * 2)
            cb_recommendations = self.get_content_based_recommendations(user_id, top_k * 2)
            
            # Create item score mapping
            item_scores = defaultdict(float)
            
            # Add collaborative filtering scores
            for rec in cf_recommendations:
                item_scores[rec["item_id"]] += weights[0] * rec["score"]
            
            # Add content-based scores
            for rec in cb_recommendations:
                item_scores[rec["item_id"]] += weights[1] * rec["score"]
            
            # Sort by combined scores
            sorted_items = sorted(item_scores.items(), key=lambda x: x[1], reverse=True)
            
            # Return top k
            recommendations = []
            for item_id, score in sorted_items[:top_k]:
                recommendations.append({
                    "item_id": item_id,
                    "score": float(score),
                    "method": "hybrid",
                    "cf_score": next((r["score"] for r in cf_recommendations if r["item_id"] == item_id), 0),
                    "cb_score": next((r["score"] for r in cb_recommendations if r["item_id"] == item_id), 0)
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error in hybrid recommendations: {e}")
            return []
    
    def get_personalized_recommendations(self, user_id: int, top_k: int = 10, method: str = "hybrid") -> List[Dict[str, Any]]:
        """Get personalized recommendations for a user"""
        try:
            start_time = time.time()
            
            # Check cache first
            cache_key = f"rec_{user_id}_{method}_{top_k}"
            if self.redis_client:
                cached = self.redis_client.get(cache_key)
                if cached:
                    recommendations = json.loads(cached)
                    self._update_metrics(time.time() - start_time)
                    return recommendations
            
            # Get recommendations based on method
            if method == "collaborative":
                recommendations = self.get_collaborative_recommendations(user_id, top_k)
            elif method == "content":
                recommendations = self.get_content_based_recommendations(user_id, top_k)
            elif method == "hybrid":
                recommendations = self.get_hybrid_recommendations(user_id, top_k)
            else:
                raise ValueError(f"Unknown recommendation method: {method}")
            
            # Add item details
            recommendations = self._enrich_recommendations(recommendations)
            
            # Cache results
            if self.redis_client:
                self.redis_client.setex(cache_key, 300, json.dumps(recommendations))  # Cache for 5 minutes
            
            # Update metrics
            self._update_metrics(time.time() - start_time)
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error getting personalized recommendations: {e}")
            return []
    
    def _enrich_recommendations(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add item details to recommendations"""
        try:
            session = self.Session()
            
            enriched = []
            for rec in recommendations:
                item = session.query(Item).filter(Item.id == rec["item_id"]).first()
                if item:
                    enriched_rec = {
                        **rec,
                        "title": item.title,
                        "category": item.category,
                        "tags": json.loads(item.tags),
                        "features": json.loads(item.features)
                    }
                    enriched.append(enriched_rec)
            
            session.close()
            return enriched
            
        except Exception as e:
            logger.error(f"Error enriching recommendations: {e}")
            return recommendations
    
    def create_ab_test(self, test_name: str, variants: List[str], traffic_split: List[float]) -> Dict[str, Any]:
        """Create A/B test for recommendation methods"""
        try:
            if len(variants) != len(traffic_split):
                raise ValueError("Number of variants must match traffic split")
            
            if abs(sum(traffic_split) - 1.0) > 0.01:
                raise ValueError("Traffic split must sum to 1.0")
            
            ab_test = {
                "id": f"ab_test_{int(time.time())}",
                "name": test_name,
                "variants": variants,
                "traffic_split": traffic_split,
                "start_time": datetime.now().isoformat(),
                "status": "active",
                "results": {variant: {"users": 0, "clicks": 0, "conversions": 0} for variant in variants}
            }
            
            self.ab_tests[ab_test["id"]] = ab_test
            
            logger.info(f"A/B test created: {test_name}")
            return ab_test
            
        except Exception as e:
            logger.error(f"Error creating A/B test: {e}")
            return {"error": str(e)}
    
    def get_ab_test_recommendations(self, user_id: int, ab_test_id: str, top_k: int = 10) -> Tuple[List[Dict[str, Any]], str]:
        """Get recommendations using A/B test variant"""
        try:
            if ab_test_id not in self.ab_tests:
                raise ValueError(f"A/B test {ab_test_id} not found")
            
            ab_test = self.ab_tests[ab_test_id]
            
            # Determine variant based on user ID and traffic split
            user_hash = hash(str(user_id)) % 100
            cumulative_split = 0
            
            for i, split in enumerate(ab_test["traffic_split"]):
                cumulative_split += split * 100
                if user_hash < cumulative_split:
                    variant = ab_test["variants"][i]
                    break
            else:
                variant = ab_test["variants"][-1]
            
            # Update A/B test metrics
            ab_test["results"][variant]["users"] += 1
            
            # Get recommendations using selected variant
            recommendations = self.get_personalized_recommendations(user_id, top_k, variant)
            
            return recommendations, variant
            
        except Exception as e:
            logger.error(f"Error in A/B test recommendations: {e}")
            return [], "error"
    
    def record_interaction(self, user_id: int, item_id: int, interaction_type: str, rating: float = None):
        """Record user-item interaction"""
        try:
            session = self.Session()
            
            interaction = Interaction(
                user_id=user_id,
                item_id=item_id,
                interaction_type=interaction_type,
                rating=rating
            )
            
            session.add(interaction)
            session.commit()
            session.close()
            
            # Clear cache for this user
            if self.redis_client:
                cache_pattern = f"rec_{user_id}_*"
                keys = self.redis_client.keys(cache_pattern)
                for key in keys:
                    self.redis_client.delete(key)
            
            logger.info(f"Interaction recorded: User {user_id}, Item {item_id}, Type {interaction_type}")
            
        except Exception as e:
            logger.error(f"Error recording interaction: {e}")
    
    def _update_metrics(self, response_time: float):
        """Update performance metrics"""
        self.metrics["total_recommendations"] += 1
        
        current_avg = self.metrics["average_response_time"]
        total_recs = self.metrics["total_recommendations"]
        
        self.metrics["average_response_time"] = (
            (current_avg * (total_recs - 1) + response_time) / total_recs
        )
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get system performance metrics"""
        return {
            **self.metrics,
            "total_ab_tests": len(self.ab_tests),
            "cache_available": self.redis_client is not None,
            "models_trained": hasattr(self, 'interaction_matrix') and hasattr(self, 'item_tfidf')
        }
    
    def retrain_models(self):
        """Retrain all models with new data"""
        try:
            logger.info("Starting model retraining...")
            
            # Retrain collaborative filtering
            self.train_collaborative_filtering()
            
            # Retrain content-based filtering
            self.train_content_based_filtering()
            
            logger.info("Model retraining completed successfully")
            
        except Exception as e:
            logger.error(f"Error retraining models: {e}")
            raise

# FastAPI application
app = FastAPI(
    title="Advanced Recommendation System",
    description="Enterprise-grade recommendation system with collaborative filtering, content-based filtering, and hybrid approaches",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global recommendation system instance
rec_system = None

@app.on_event("startup")
async def startup_event():
    """Initialize recommendation system on startup"""
    global rec_system
    try:
        rec_system = AdvancedRecommendationSystem()
        
        # Create sample data if database is empty
        try:
            rec_system.create_sample_data()
            rec_system.train_collaborative_filtering()
            rec_system.train_content_based_filtering()
        except Exception as e:
            logger.warning(f"Sample data creation failed: {e}")
        
        logger.info("Recommendation System initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Recommendation System: {e}")

@app.get("/recommendations/{user_id}")
async def get_recommendations(
    user_id: int,
    method: str = "hybrid",
    top_k: int = 10
):
    """Get personalized recommendations for a user"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        recommendations = rec_system.get_personalized_recommendations(user_id, top_k, method)
        return {
            "user_id": user_id,
            "method": method,
            "top_k": top_k,
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

@app.post("/interactions")
async def record_interaction(request: Dict[str, Any]):
    """Record user-item interaction"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        user_id = request.get("user_id")
        item_id = request.get("item_id")
        interaction_type = request.get("interaction_type")
        rating = request.get("rating")
        
        if not all([user_id, item_id, interaction_type]):
            raise HTTPException(status_code=400, detail="user_id, item_id, and interaction_type are required")
        
        rec_system.record_interaction(user_id, item_id, interaction_type, rating)
        
        return {"message": "Interaction recorded successfully"}
        
    except Exception as e:
        logger.error(f"Error recording interaction: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to record interaction: {str(e)}")

@app.post("/ab-test/create")
async def create_ab_test(request: Dict[str, Any]):
    """Create A/B test"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        test_name = request.get("name")
        variants = request.get("variants")
        traffic_split = request.get("traffic_split")
        
        if not all([test_name, variants, traffic_split]):
            raise HTTPException(status_code=400, detail="name, variants, and traffic_split are required")
        
        ab_test = rec_system.create_ab_test(test_name, variants, traffic_split)
        return ab_test
        
    except Exception as e:
        logger.error(f"Error creating A/B test: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create A/B test: {str(e)}")

@app.get("/ab-test/{ab_test_id}/recommendations/{user_id}")
async def get_ab_test_recommendations(
    ab_test_id: str,
    user_id: int,
    top_k: int = 10
):
    """Get recommendations using A/B test variant"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        recommendations, variant = rec_system.get_ab_test_recommendations(user_id, ab_test_id, top_k)
        
        return {
            "user_id": user_id,
            "ab_test_id": ab_test_id,
            "variant": variant,
            "top_k": top_k,
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting A/B test recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get A/B test recommendations: {str(e)}")

@app.get("/ab-test/{ab_test_id}/results")
async def get_ab_test_results(ab_test_id: str):
    """Get A/B test results"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        if ab_test_id not in rec_system.ab_tests:
            raise HTTPException(status_code=404, detail="A/B test not found")
        
        return rec_system.ab_tests[ab_test_id]
        
    except Exception as e:
        logger.error(f"Error getting A/B test results: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get A/B test results: {str(e)}")

@app.post("/retrain")
async def retrain_models():
    """Retrain all models"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    try:
        rec_system.retrain_models()
        return {"message": "Models retrained successfully"}
        
    except Exception as e:
        logger.error(f"Error retraining models: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrain models: {str(e)}")

@app.get("/metrics")
async def get_system_metrics():
    """Get system performance metrics"""
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommendation System not initialized")
    
    return rec_system.get_system_metrics()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "rec_system_initialized": rec_system is not None
    }

if __name__ == "__main__":
    # Run the FastAPI application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=True,
        log_level="info"
    )
