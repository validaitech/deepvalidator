from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.data.validator import DataValidator
from app.model.validator import ModelValidator
from app.schemas.validation import (
    DataValidationRequest,
    DataValidationResponse,
    ModelValidationRequest,
    ModelValidationResponse
)
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/data", response_model=DataValidationResponse)
async def validate_data(
    request: DataValidationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Validate data against schema and quality rules"""
    try:
        validator = DataValidator()
        
        # Run validation based on request type
        results = {}
        
        if request.schema_validation:
            results["schema"] = await validator.validate_schema(
                request.data, 
                request.schema_rules
            )
        
        if request.quality_checks:
            results["quality"] = await validator.validate_quality(
                request.data,
                request.quality_rules
            )
        
        if request.drift_detection:
            results["drift"] = await validator.detect_drift(
                request.data,
                request.reference_data
            )
        
        # Calculate overall score
        overall_score = validator.calculate_overall_score(results)
        
        logger.info(f"Data validation completed with score: {overall_score}")
        
        return DataValidationResponse(
            validation_id=f"dv_{hash(str(request.data))}"[:16],
            overall_score=overall_score,
            results=results,
            passed=overall_score >= 0.8
        )
        
    except Exception as e:
        logger.error(f"Data validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Data validation failed: {str(e)}"
        )

@router.post("/model", response_model=ModelValidationResponse)
async def validate_model(
    request: ModelValidationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Validate model outputs for hallucination, factual consistency, etc."""
    try:
        validator = ModelValidator()
        
        results = {}
        
        # Run different validation checks
        if "hallucination" in request.validation_types:
            results["hallucination"] = await validator.check_hallucination(
                request.input_text,
                request.output_text,
                request.context
            )
        
        if "factual_consistency" in request.validation_types:
            results["factual_consistency"] = await validator.check_factual_consistency(
                request.output_text,
                request.reference_texts
            )
        
        if "toxicity" in request.validation_types:
            results["toxicity"] = await validator.check_toxicity(
                request.output_text
            )
        
        if "similarity" in request.validation_types:
            results["similarity"] = await validator.check_similarity(
                request.output_text,
                request.reference_texts
            )
        
        # Calculate overall score
        overall_score = validator.calculate_overall_score(results)
        
        logger.info(f"Model validation completed with score: {overall_score}")
        
        return ModelValidationResponse(
            validation_id=f"mv_{hash(str(request.output_text))}"[:16],
            overall_score=overall_score,
            results=results,
            passed=overall_score >= 0.7
        )
        
    except Exception as e:
        logger.error(f"Model validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model validation failed: {str(e)}"
        )

@router.post("/rag")
async def validate_rag(
    query: str,
    retrieved_context: str,
    generated_answer: str,
    db: AsyncSession = Depends(get_db)
):
    """Validate RAG pipeline - retrieval quality and generation faithfulness"""
    try:
        validator = ModelValidator()
        
        # Check retrieval relevance
        retrieval_score = await validator.check_retrieval_relevance(
            query, retrieved_context
        )
        
        # Check generation faithfulness
        faithfulness_score = await validator.check_faithfulness(
            retrieved_context, generated_answer
        )
        
        # Check for hallucinations
        hallucination_score = await validator.check_hallucination(
            query, generated_answer, retrieved_context
        )
        
        overall_score = (retrieval_score + faithfulness_score + (1 - hallucination_score)) / 3
        
        results = {
            "retrieval_relevance": retrieval_score,
            "generation_faithfulness": faithfulness_score,
            "hallucination_score": hallucination_score,
            "overall_score": overall_score
        }
        
        logger.info(f"RAG validation completed with score: {overall_score}")
        
        return {
            "validation_id": f"rag_{hash(query + generated_answer)}"[:16],
            "results": results,
            "passed": overall_score >= 0.75
        }
        
    except Exception as e:
        logger.error(f"RAG validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"RAG validation failed: {str(e)}"
        )

@router.post("/summarization")
async def validate_summarization(
    original_text: str,
    summary: str,
    db: AsyncSession = Depends(get_db)
):
    """Validate summarization quality"""
    try:
        validator = ModelValidator()
        
        # Check faithfulness
        faithfulness = await validator.check_faithfulness(original_text, summary)
        
        # Check coverage (how much of important content is covered)
        coverage = await validator.check_coverage(original_text, summary)
        
        # Check conciseness
        conciseness = await validator.check_conciseness(original_text, summary)
        
        # Calculate ROUGE scores
        rouge_scores = validator.calculate_rouge_scores(original_text, summary)
        
        overall_score = (faithfulness + coverage + conciseness) / 3
        
        results = {
            "faithfulness": faithfulness,
            "coverage": coverage,
            "conciseness": conciseness,
            "rouge_scores": rouge_scores,
            "overall_score": overall_score
        }
        
        logger.info(f"Summarization validation completed with score: {overall_score}")
        
        return {
            "validation_id": f"sum_{hash(summary)}"[:16],
            "results": results,
            "passed": overall_score >= 0.7
        }
        
    except Exception as e:
        logger.error(f"Summarization validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Summarization validation failed: {str(e)}"
        )
