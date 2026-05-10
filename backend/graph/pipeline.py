from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging
import asyncio

logger = logging.getLogger(__name__)

class BaseGraphComponent(ABC):
    """Abstract base class for knowledge graph components."""
    
    @abstractmethod
    async def process(self, input_data: Any) -> Any:
        """Process input data and return results."""
        pass

class EntityExtractor(BaseGraphComponent):
    """Extracts entities from text."""
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract entities from text.
        
        Args:
            input_data: Dictionary containing:
                - text: The text to extract entities from
                
        Returns:
            Dictionary containing extracted entities
        """
        text = input_data.get("text", "")
        
        if not text:
            return {"error": "No text provided"}
        
        # Simple entity extraction (in reality, we'd use NLP models like spaCy or transformers)
        # We'll simulate by extracting capitalized words as entities
        import re
        # Find words that start with capital letter (simplified)
        entities = re.findall(r'\b[A-Z][a-z]+\b', text)
        # Also include multi-word entities (simplified)
        # In a real system, we would use NER
        
        # Remove duplicates and return
        unique_entities = list(set(entities))
        
        return {
            "text": text,
            "entities": unique_entities,
            "entity_count": len(unique_entities)
        }

class RelationshipExtractor(BaseGraphComponent):
    """Extracts relationships between entities."""
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract relationships between entities.
        
        Args:
            input_data: Dictionary containing:
                - entities: List of entities
                - text: The text to extract relationships from
                
        Returns:
            Dictionary containing extracted relationships
        """
        entities = input_data.get("entities", [])
        text = input_data.get("text", "")
        
        if not entities or not text:
            return {"error": "Entities and text are required"}
        
        # Simple relationship extraction (in reality, we'd use dependency parsing or pattern matching)
        # We'll simulate by looking for verbs between entities
        relationships = []
        
        # For simplicity, we'll just create some dummy relationships
        if len(entities) >= 2:
            for i in range(len(entities)-1):
                relationships.append({
                    "source": entities[i],
                    "target": entities[i+1],
                    "relationship": "related_to",
                    "confidence": 0.8
                })
        
        return {
            "entities": entities,
            "relationships": relationships,
            "relationship_count": len(relationships)
        }

class KnowledgeGraphStore(BaseGraphComponent):
    """Stores and retrieves data from a knowledge graph (Neo4j)."""
    
    def __init__(self):
        # In a real implementation, we would initialize the Neo4j driver here
        # For now, we'll simulate
        pass
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store or retrieve from knowledge graph.
        
        Args:
            input_data: Dictionary containing:
                - operation: Either "add_entity", "add_relationship", "query", etc.
                - data: The data to store or query parameters
                
        Returns:
            Dictionary containing operation results
        """
        operation = input_data.get("operation", "")
        
        if operation == "add_entity":
            entity = input_data.get("entity")
            entity_type = input_data.get("entity_type", "Entity")
            properties = input_data.get("properties", {})
            
            if not entity:
                return {"error": "No entity provided"}
            
            # Simulate adding entity to Neo4j
            return {
                "operation": "add_entity",
                "entity": entity,
                "entity_type": entity_type,
                "properties": properties,
                "status": "completed",
                "message": f"Entity '{entity}' added to knowledge graph"
            }
            
        elif operation == "add_relationship":
            source = input_data.get("source")
            target = input_data.get("target")
            relationship_type = input_data.get("relationship_type", "RELATED_TO")
            properties = input_data.get("properties", {})
            
            if not source or not target:
                return {"error": "Source and target entities are required"}
            
            # Simulate adding relationship to Neo4j
            return {
                "operation": "add_relationship",
                "source": source,
                "target": target,
                "relationship_type": relationship_type,
                "properties": properties,
                "status": "completed",
                "message": f"Relationship '{source} -[{relationship_type}]-> {target}' added to knowledge graph"
            }
            
        elif operation == "query":
            query = input_data.get("query", "")
            
            if not query:
                return {"error": "No query provided"}
            
            # Simulate querying Neo4j
            # In reality, we would run a Cypher query
            results = [
                {"entity": "ExampleEntity1", "type": "Concept"},
                {"entity": "ExampleEntity2", "type": "Concept"}
            ]
            
            return {
                "operation": "query",
                "query": query,
                "results": results,
                "result_count": len(results)
            }
        
        else:
            return {"error": f"Unknown operation: {operation}"}

class KnowledgeGraphPipeline:
    """Complete knowledge graph pipeline for extracting and storing knowledge."""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.relationship_extractor = RelationshipExtractor()
        self.kg_store = KnowledgeGraphStore()
    
    async def extract_and_store(self, text: str) -> Dict[str, Any]:
        """Extract entities and relationships from text and store them in the knowledge graph.
        
        Args:
            text: The text to process
            
        Returns:
            Dictionary containing extraction and storage results
        """
        if not text:
            return {"error": "No text provided"}
        
        # Step 1: Extract entities
        entity_result = await self.entity_extractor.process({
            "text": text
        })
        
        if "error" in entity_result:
            return entity_result
        
        entities = entity_result["entities"]
        
        # Step 2: Extract relationships
        relationship_result = await self.relationship_extractor.process({
            "entities": entities,
            "text": text
        })
        
        if "error" in relationship_result:
            return relationship_result
        
        relationships = relationship_result["relationships"]
        
        # Step 3: Store entities in knowledge graph
        stored_entities = []
        for entity in entities:
            store_result = await self.kg_store.process({
                "operation": "add_entity",
                "entity": entity,
                "entity_type": "Concept",
                "properties": {"source_text": text[:100]}  # Store first 100 chars as property
            })
            if "error" not in store_result:
                stored_entities.append(entity)
        
        # Step 4: Store relationships in knowledge graph
        stored_relationships = []
        for rel in relationships:
            store_result = await self.kg_store.process({
                "operation": "add_relationship",
                "source": rel["source"],
                "target": rel["target"],
                "relationship_type": rel["relationship"],
                "properties": {"confidence": rel["confidence"]}
            })
            if "error" not in store_result:
                stored_relationships.append(rel)
        
        return {
            "text_processed": True,
            "entities_extracted": len(entities),
            "relationships_extracted": len(relationships),
            "entities_stored": len(stored_entities),
            "relationships_stored": len(stored_relationships),
            "entities": entities,
            "relationships": relationships
        }
    
    async def query_knowledge_graph(self, query: str) -> Dict[str, Any]:
        """Query the knowledge graph.
        
        Args:
            query: The query to execute (in a real system, this would be Cypher)
            
        Returns:
            Dictionary containing query results
        """
        if not query:
            return {"error": "No query provided"}
        
        result = await self.kg_store.process({
            "operation": "query",
            "query": query
        })
        
        return result

# Global knowledge graph pipeline instance
kg_pipeline = KnowledgeGraphPipeline()