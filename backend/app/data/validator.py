import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from great_expectations.core import ExpectationSuite
from great_expectations.dataset import PandasDataset
import asyncio

from app.core.logging import get_logger

logger = get_logger(__name__)

class DataValidator:
    """Data validation engine for schema, quality, and drift detection"""
    
    def __init__(self):
        self.validation_results = {}
    
    async def validate_schema(self, data: Dict[str, Any], schema_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data against schema rules"""
        try:
            df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            results = {
                "passed": True,
                "errors": [],
                "warnings": [],
                "score": 1.0
            }
            
            # Check required columns
            if "required_columns" in schema_rules:
                missing_columns = set(schema_rules["required_columns"]) - set(df.columns)
                if missing_columns:
                    results["passed"] = False
                    results["errors"].append(f"Missing required columns: {missing_columns}")
                    results["score"] *= 0.5
            
            # Check data types
            if "column_types" in schema_rules:
                for column, expected_type in schema_rules["column_types"].items():
                    if column in df.columns:
                        try:
                            if expected_type == "int":
                                pd.to_numeric(df[column], errors='raise')
                            elif expected_type == "float":
                                pd.to_numeric(df[column], errors='raise')
                            elif expected_type == "datetime":
                                pd.to_datetime(df[column], errors='raise')
                        except Exception as e:
                            results["warnings"].append(f"Column {column} type mismatch: expected {expected_type}")
                            results["score"] *= 0.9
            
            # Check value ranges
            if "value_ranges" in schema_rules:
                for column, range_config in schema_rules["value_ranges"].items():
                    if column in df.columns:
                        min_val = range_config.get("min")
                        max_val = range_config.get("max")
                        
                        if min_val is not None and df[column].min() < min_val:
                            results["errors"].append(f"Column {column} has values below minimum: {min_val}")
                            results["passed"] = False
                            results["score"] *= 0.8
                        
                        if max_val is not None and df[column].max() > max_val:
                            results["errors"].append(f"Column {column} has values above maximum: {max_val}")
                            results["passed"] = False
                            results["score"] *= 0.8
            
            return results
            
        except Exception as e:
            logger.error(f"Schema validation failed: {str(e)}")
            return {
                "passed": False,
                "errors": [f"Schema validation error: {str(e)}"],
                "warnings": [],
                "score": 0.0
            }
    
    async def validate_quality(self, data: Dict[str, Any], quality_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data quality"""
        try:
            df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            results = {
                "passed": True,
                "errors": [],
                "warnings": [],
                "score": 1.0,
                "metrics": {}
            }
            
            # Check null values
            null_threshold = quality_rules.get("null_threshold", 0.1)
            null_ratios = df.isnull().sum() / len(df)
            
            for column, null_ratio in null_ratios.items():
                results["metrics"][f"{column}_null_ratio"] = null_ratio
                if null_ratio > null_threshold:
                    results["warnings"].append(f"Column {column} has high null ratio: {null_ratio:.2f}")
                    results["score"] *= 0.9
            
            # Check duplicate rows
            duplicate_threshold = quality_rules.get("duplicate_threshold", 0.05)
            duplicate_ratio = df.duplicated().sum() / len(df)
            results["metrics"]["duplicate_ratio"] = duplicate_ratio
            
            if duplicate_ratio > duplicate_threshold:
                results["warnings"].append(f"High duplicate ratio: {duplicate_ratio:.2f}")
                results["score"] *= 0.9
            
            # Check outliers using IQR method
            if quality_rules.get("outlier_detection", True):
                numeric_columns = df.select_dtypes(include=[np.number]).columns
                outlier_counts = {}
                
                for column in numeric_columns:
                    Q1 = df[column].quantile(0.25)
                    Q3 = df[column].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
                    outlier_ratio = len(outliers) / len(df)
                    outlier_counts[column] = outlier_ratio
                    results["metrics"][f"{column}_outlier_ratio"] = outlier_ratio
                    
                    if outlier_ratio > 0.1:  # 10% outlier threshold
                        results["warnings"].append(f"Column {column} has high outlier ratio: {outlier_ratio:.2f}")
                        results["score"] *= 0.95
            
            return results
            
        except Exception as e:
            logger.error(f"Quality validation failed: {str(e)}")
            return {
                "passed": False,
                "errors": [f"Quality validation error: {str(e)}"],
                "warnings": [],
                "score": 0.0,
                "metrics": {}
            }
    
    async def detect_drift(self, current_data: Dict[str, Any], reference_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect data drift between current and reference datasets"""
        try:
            current_df = pd.DataFrame(current_data) if isinstance(current_data, list) else pd.DataFrame([current_data])
            reference_df = pd.DataFrame(reference_data) if isinstance(reference_data, list) else pd.DataFrame([reference_data])
            
            results = {
                "drift_detected": False,
                "drift_scores": {},
                "warnings": [],
                "score": 1.0
            }
            
            # Statistical drift detection for numerical columns
            numeric_columns = current_df.select_dtypes(include=[np.number]).columns
            
            for column in numeric_columns:
                if column in reference_df.columns:
                    # Calculate mean and std differences
                    current_mean = current_df[column].mean()
                    reference_mean = reference_df[column].mean()
                    current_std = current_df[column].std()
                    reference_std = reference_df[column].std()
                    
                    mean_diff = abs(current_mean - reference_mean) / reference_mean if reference_mean != 0 else 0
                    std_diff = abs(current_std - reference_std) / reference_std if reference_std != 0 else 0
                    
                    drift_score = (mean_diff + std_diff) / 2
                    results["drift_scores"][column] = drift_score
                    
                    if drift_score > 0.2:  # 20% drift threshold
                        results["drift_detected"] = True
                        results["warnings"].append(f"Drift detected in column {column}: score {drift_score:.2f}")
                        results["score"] *= 0.8
            
            # Categorical drift detection
            categorical_columns = current_df.select_dtypes(include=['object']).columns
            
            for column in categorical_columns:
                if column in reference_df.columns:
                    current_dist = current_df[column].value_counts(normalize=True)
                    reference_dist = reference_df[column].value_counts(normalize=True)
                    
                    # Calculate Jensen-Shannon divergence
                    all_categories = set(current_dist.index) | set(reference_dist.index)
                    
                    js_divergence = 0
                    for category in all_categories:
                        p = current_dist.get(category, 0)
                        q = reference_dist.get(category, 0)
                        m = (p + q) / 2
                        
                        if p > 0 and m > 0:
                            js_divergence += p * np.log2(p / m)
                        if q > 0 and m > 0:
                            js_divergence += q * np.log2(q / m)
                    
                    js_divergence = js_divergence / 2
                    results["drift_scores"][column] = js_divergence
                    
                    if js_divergence > 0.1:  # JS divergence threshold
                        results["drift_detected"] = True
                        results["warnings"].append(f"Distribution drift in {column}: JS divergence {js_divergence:.3f}")
                        results["score"] *= 0.8
            
            return results
            
        except Exception as e:
            logger.error(f"Drift detection failed: {str(e)}")
            return {
                "drift_detected": False,
                "drift_scores": {},
                "warnings": [f"Drift detection error: {str(e)}"],
                "score": 0.0
            }
    
    def calculate_overall_score(self, results: Dict[str, Any]) -> float:
        """Calculate overall validation score"""
        scores = []
        for validation_type, result in results.items():
            if isinstance(result, dict) and "score" in result:
                scores.append(result["score"])
        
        return sum(scores) / len(scores) if scores else 0.0
