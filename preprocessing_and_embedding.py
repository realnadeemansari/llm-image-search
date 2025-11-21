"""
Enterprise-Grade Image Preprocessing & Embedding Pipeline
----------------------------------------------------------
Generates CLIP embeddings for efficient semantic search
"""

import os
import torch
import numpy as np
import pandas as pd
from PIL import Image
from tqdm import tqdm
import pickle
from pathlib import Path
import clip
import faiss
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingPipeline:
    """Manages image embedding generation and indexing"""
    
    def __init__(self, image_dir="images", output_dir="embeddings", 
                 model_name="ViT-B/32", batch_size=32):
        self.image_dir = Path(image_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.batch_size = batch_size
        
        # Initialize CLIP model
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading CLIP model on {self.device}")
        self.model, self.preprocess = clip.load(model_name, device=self.device)
        self.model.eval()
        
    def load_image(self, img_path):
        """Load and preprocess image"""
        try:
            img = Image.open(img_path).convert("RGB")
            return self.preprocess(img)
        except Exception as e:
            logger.error(f"Error loading {img_path}: {e}")
            return None
    
    def generate_embeddings(self, force_regenerate=False):
        """Generate embeddings for all images"""
        embeddings_path = self.output_dir / "image_embeddings.pkl"
        metadata_path = self.output_dir / "metadata.pkl"
        
        if not force_regenerate and embeddings_path.exists():
            logger.info("Loading existing embeddings...")
            with open(embeddings_path, "rb") as f:
                embeddings = pickle.load(f)
            with open(metadata_path, "rb") as f:
                metadata = pickle.load(f)
            return embeddings, metadata
        
        # Get all image files
        image_files = sorted(list(self.image_dir.glob("*.jpg")))
        logger.info(f"Processing {len(image_files)} images...")
        
        embeddings = []
        metadata = []
        
        # Process in batches
        for i in tqdm(range(0, len(image_files), self.batch_size)):
            batch_files = image_files[i:i + self.batch_size]
            batch_images = []
            batch_valid_files = []
            
            # Load batch
            for img_path in batch_files:
                img_tensor = self.load_image(img_path)
                if img_tensor is not None:
                    batch_images.append(img_tensor)
                    batch_valid_files.append(img_path)
            
            if not batch_images:
                continue
            
            # Generate embeddings
            with torch.no_grad():
                batch_tensor = torch.stack(batch_images).to(self.device)
                batch_embeddings = self.model.encode_image(batch_tensor)
                batch_embeddings = batch_embeddings.cpu().numpy()
                batch_embeddings = batch_embeddings / np.linalg.norm(
                    batch_embeddings, axis=1, keepdims=True
                )
            
            embeddings.extend(batch_embeddings)
            metadata.extend([{
                "filename": f.name,
                "path": str(f),
                "index": len(metadata) + j
            } for j, f in enumerate(batch_valid_files)])
        
        embeddings = np.array(embeddings).astype('float32')
        
        # Save embeddings
        logger.info(f"Saving {len(embeddings)} embeddings...")
        with open(embeddings_path, "wb") as f:
            pickle.dump(embeddings, f)
        with open(metadata_path, "wb") as f:
            pickle.dump(metadata, f)
        
        return embeddings, metadata
    
    def build_faiss_index(self, embeddings, use_gpu=False):
        """Build FAISS index for efficient similarity search"""
        logger.info("Building FAISS index...")
        dimension = embeddings.shape[1]
        
        # Use IVF index for better performance on large datasets
        nlist = min(100, len(embeddings) // 10)  # Number of clusters
        quantizer = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        index = faiss.IndexIVFFlat(quantizer, dimension, nlist, faiss.METRIC_INNER_PRODUCT)
        
        # Train index
        index.train(embeddings)
        index.add(embeddings)
        
        # Optimize search parameters
        index.nprobe = 10  # Number of clusters to search
        
        # Save index
        index_path = self.output_dir / "faiss_index.bin"
        faiss.write_index(index, str(index_path))
        logger.info(f"FAISS index saved to {index_path}")
        
        return index
    
    def encode_text_query(self, query):
        """Encode text query to embedding"""
        with torch.no_grad():
            text_tokens = clip.tokenize([query]).to(self.device)
            text_embedding = self.model.encode_text(text_tokens)
            text_embedding = text_embedding.cpu().numpy()
            text_embedding = text_embedding / np.linalg.norm(text_embedding)
        return text_embedding.astype('float32')
    
    def search(self, query, index, metadata, k=5):
        """Search for similar images"""
        query_embedding = self.encode_text_query(query)
        distances, indices = index.search(query_embedding, k)
        
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(metadata):
                result = metadata[idx].copy()
                result['similarity'] = float(dist)
                result['rank'] = i + 1
                results.append(result)
        
        return results


def main():
    """Main preprocessing pipeline"""
    # Initialize pipeline
    pipeline = EmbeddingPipeline(
        image_dir="images",
        output_dir="embeddings",
        batch_size=32
    )
    
    # Generate embeddings
    embeddings, metadata = pipeline.generate_embeddings(force_regenerate=False)
    logger.info(f"Generated {len(embeddings)} embeddings")
    
    # Build FAISS index
    index = pipeline.build_faiss_index(embeddings)
    
    # Test search
    test_query = "sunset over mountains"
    results = pipeline.search(test_query, index, metadata, k=5)
    
    logger.info(f"\nTest search for '{test_query}':")
    for result in results:
        logger.info(f"  {result['filename']} - Similarity: {result['similarity']:.4f}")
    
    logger.info("\n✅ Preprocessing complete! Ready for deployment.")


if __name__ == "__main__":
    main()