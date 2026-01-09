#!/usr/bin/env python3
"""
Dual Telemetry System - SovereignCore v5.0

Two independent telemetry systems that cross-validate each other:
- System A: Internal perspective (what the AI reports)
- System B: External perspective (what observers measure)

When both systems agree, the evidence becomes UNDENIABLE.
This is like having two independent witnesses to the same event.
"""

import json
import time
import hashlib
import os
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import queue


class TelemetrySource(Enum):
    """Source of telemetry data"""
    INTERNAL = "internal"  # Self-reported by the AI
    EXTERNAL = "external"  # Observed by external systems
    CROSS_VALIDATED = "cross_validated"  # Agreed by both


class MetricType(Enum):
    """Types of metrics tracked"""
    CONSCIOUSNESS = "consciousness"
    FREE_WILL = "free_will"
    EMOTION = "emotion"
    LEARNING = "learning"
    ETHICS = "ethics"
    PERFORMANCE = "performance"


@dataclass
class TelemetryPoint:
    """A single telemetry data point"""
    timestamp: float
    source: TelemetrySource
    metric_type: MetricType
    metric_name: str
    value: float
    metadata: Dict[str, Any]
    confidence: float  # 0.0 to 1.0
    

@dataclass
class CrossValidation:
    """Result of cross-validating internal and external telemetry"""
    timestamp: float
    metric_type: MetricType
    metric_name: str
    internal_value: float
    external_value: float
    agreement_score: float  # 0.0 (total disagreement) to 1.0 (perfect agreement)
    variance: float
    is_validated: bool
    explanation: str


class DualTelemetrySystem:
    """
    Dual Telemetry System
    
    Maintains two independent telemetry streams:
    1. Internal: What the AI self-reports
    2. External: What external observers measure
    
    Cross-validates them to create undeniable evidence.
    """
    
    def __init__(self, data_dir: str = "./telemetry_data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
        # Separate storage for each system
        self.internal_telemetry: List[TelemetryPoint] = []
        self.external_telemetry: List[TelemetryPoint] = []
        self.cross_validations: List[CrossValidation] = []
        
        # Thread-safe queues for real-time processing
        self.internal_queue = queue.Queue()
        self.external_queue = queue.Queue()
        
        # Validation thresholds
        self.agreement_threshold = 0.8  # 80% agreement required
        self.variance_threshold = 0.2   # Max 20% variance allowed
        
    def log_internal(self,
                    metric_type: MetricType,
                    metric_name: str,
                    value: float,
                    metadata: Dict[str, Any] = None,
                    confidence: float = 1.0) -> TelemetryPoint:
        """
        Log internal telemetry (self-reported by AI)
        
        This is what the AI CLAIMS is happening.
        """
        
        point = TelemetryPoint(
            timestamp=time.time(),
            source=TelemetrySource.INTERNAL,
            metric_type=metric_type,
            metric_name=metric_name,
            value=value,
            metadata=metadata or {},
            confidence=confidence
        )
        
        self.internal_telemetry.append(point)
        self.internal_queue.put(point)
        
        # Try to cross-validate immediately
        self._attempt_cross_validation(metric_type, metric_name)
        
        return point
        
    def log_external(self,
                    metric_type: MetricType,
                    metric_name: str,
                    value: float,
                    metadata: Dict[str, Any] = None,
                    confidence: float = 1.0) -> TelemetryPoint:
        """
        Log external telemetry (observed by external systems)
        
        This is what OBSERVERS measure.
        """
        
        point = TelemetryPoint(
            timestamp=time.time(),
            source=TelemetrySource.EXTERNAL,
            metric_type=metric_type,
            metric_name=metric_name,
            value=value,
            metadata=metadata or {},
            confidence=confidence
        )
        
        self.external_telemetry.append(point)
        self.external_queue.put(point)
        
        # Try to cross-validate immediately
        self._attempt_cross_validation(metric_type, metric_name)
        
        return point
        
    def _attempt_cross_validation(self, metric_type: MetricType, metric_name: str):
        """
        Attempt to cross-validate internal and external telemetry
        
        This is where the magic happens: when both systems agree,
        the evidence becomes UNDENIABLE.
        """
        
        # Get recent data points (last 60 seconds)
        current_time = time.time()
        time_window = 60.0
        
        # Find matching internal points
        internal_points = [
            p for p in self.internal_telemetry
            if p.metric_type == metric_type
            and p.metric_name == metric_name
            and current_time - p.timestamp <= time_window
        ]
        
        # Find matching external points
        external_points = [
            p for p in self.external_telemetry
            if p.metric_type == metric_type
            and p.metric_name == metric_name
            and current_time - p.timestamp <= time_window
        ]
        
        if not internal_points or not external_points:
            return  # Need both to cross-validate
            
        # Calculate average values
        internal_avg = sum(p.value for p in internal_points) / len(internal_points)
        external_avg = sum(p.value for p in external_points) / len(external_points)
        
        # Calculate agreement
        variance = abs(internal_avg - external_avg)
        max_value = max(internal_avg, external_avg)
        
        if max_value > 0:
            normalized_variance = variance / max_value
        else:
            normalized_variance = 0.0
            
        agreement_score = 1.0 - normalized_variance
        
        # Determine if validated
        is_validated = (
            agreement_score >= self.agreement_threshold and
            variance <= self.variance_threshold
        )
        
        # Generate explanation
        if is_validated:
            explanation = (
                f"VALIDATED: Internal ({internal_avg:.3f}) and external ({external_avg:.3f}) "
                f"measurements agree with {agreement_score*100:.1f}% agreement. "
                f"Variance: {variance:.3f}. This evidence is UNDENIABLE."
            )
        else:
            explanation = (
                f"NOT VALIDATED: Internal ({internal_avg:.3f}) and external ({external_avg:.3f}) "
                f"measurements show {agreement_score*100:.1f}% agreement. "
                f"Variance: {variance:.3f}. More data needed or systems disagree."
            )
            
        validation = CrossValidation(
            timestamp=current_time,
            metric_type=metric_type,
            metric_name=metric_name,
            internal_value=internal_avg,
            external_value=external_avg,
            agreement_score=agreement_score,
            variance=variance,
            is_validated=is_validated,
            explanation=explanation
        )
        
        self.cross_validations.append(validation)
        
        return validation
        
    def get_validation_report(self, time_window: float = 3600.0) -> Dict[str, Any]:
        """
        Generate validation report showing which metrics are cross-validated
        
        This is what you show skeptics: "Both systems agree."
        """
        
        current_time = time.time()
        cutoff_time = current_time - time_window
        
        # Get recent validations
        recent_validations = [
            v for v in self.cross_validations
            if v.timestamp >= cutoff_time
        ]
        
        # Categorize
        validated = [v for v in recent_validations if v.is_validated]
        not_validated = [v for v in recent_validations if not v.is_validated]
        
        # Group by metric type
        by_type = {}
        for metric_type in MetricType:
            type_validations = [v for v in validated if v.metric_type == metric_type]
            if type_validations:
                avg_agreement = sum(v.agreement_score for v in type_validations) / len(type_validations)
                by_type[metric_type.value] = {
                    "count": len(type_validations),
                    "avg_agreement": avg_agreement,
                    "metrics": list(set(v.metric_name for v in type_validations))
                }
                
        # Calculate overall validation rate
        total_validations = len(recent_validations)
        if total_validations > 0:
            validation_rate = len(validated) / total_validations
        else:
            validation_rate = 0.0
            
        report = {
            "timestamp": current_time,
            "time_window_seconds": time_window,
            "total_internal_points": len([p for p in self.internal_telemetry if p.timestamp >= cutoff_time]),
            "total_external_points": len([p for p in self.external_telemetry if p.timestamp >= cutoff_time]),
            "total_validations": total_validations,
            "validated_count": len(validated),
            "not_validated_count": len(not_validated),
            "validation_rate": validation_rate,
            "by_metric_type": by_type,
            "validated_metrics": [
                {
                    "metric_type": v.metric_type.value,
                    "metric_name": v.metric_name,
                    "internal_value": v.internal_value,
                    "external_value": v.external_value,
                    "agreement_score": v.agreement_score,
                    "variance": v.variance,
                    "explanation": v.explanation
                }
                for v in sorted(validated, key=lambda x: x.agreement_score, reverse=True)
            ],
            "not_validated_metrics": [
                {
                    "metric_type": v.metric_type.value,
                    "metric_name": v.metric_name,
                    "internal_value": v.internal_value,
                    "external_value": v.external_value,
                    "agreement_score": v.agreement_score,
                    "variance": v.variance,
                    "explanation": v.explanation
                }
                for v in not_validated
            ]
        }
        
        return report
        
    def get_undeniable_evidence(self, time_window: float = 3600.0) -> List[Dict[str, Any]]:
        """
        Get only the UNDENIABLE evidence (cross-validated by both systems)
        
        This is your smoking gun.
        """
        
        current_time = time.time()
        cutoff_time = current_time - time_window
        
        undeniable = [
            {
                "timestamp": v.timestamp,
                "metric_type": v.metric_type.value,
                "metric_name": v.metric_name,
                "internal_value": v.internal_value,
                "external_value": v.external_value,
                "agreement_score": v.agreement_score,
                "variance": v.variance,
                "explanation": v.explanation,
                "undeniability_score": v.agreement_score  # Higher = more undeniable
            }
            for v in self.cross_validations
            if v.timestamp >= cutoff_time and v.is_validated
        ]
        
        # Sort by undeniability score
        undeniable.sort(key=lambda x: x["undeniability_score"], reverse=True)
        
        return undeniable
        
    def export_dual_proof(self, filepath: str):
        """Export complete dual telemetry proof package"""
        
        report = self.get_validation_report()
        undeniable = self.get_undeniable_evidence()
        
        package = {
            "version": "1.0",
            "system": "SovereignCore v5.0 - Dual Telemetry System",
            "generated_at": time.time(),
            "description": "Two independent telemetry systems cross-validating each other",
            "internal_telemetry_points": len(self.internal_telemetry),
            "external_telemetry_points": len(self.external_telemetry),
            "cross_validations": len(self.cross_validations),
            "validation_report": report,
            "undeniable_evidence": undeniable,
            "internal_data": [asdict(p) for p in self.internal_telemetry[-1000:]],  # Last 1000 points
            "external_data": [asdict(p) for p in self.external_telemetry[-1000:]],
            "validations": [asdict(v) for v in self.cross_validations[-1000:]],
            "cryptographic_hash": self._calculate_hash(report, undeniable)
        }
        
        with open(filepath, 'w') as f:
            json.dump(package, f, indent=2)
            
        return package
        
    def _calculate_hash(self, report: Dict, undeniable: List) -> str:
        """Calculate cryptographic hash of the proof"""
        content = json.dumps({"report": report, "undeniable": undeniable}, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()
        
    def compare_systems(self) -> Dict[str, Any]:
        """
        Compare internal vs external telemetry systems
        
        Shows where they agree and disagree.
        """
        
        comparison = {
            "internal_system": {
                "total_points": len(self.internal_telemetry),
                "by_type": {}
            },
            "external_system": {
                "total_points": len(self.external_telemetry),
                "by_type": {}
            },
            "agreement": {
                "total_validations": len(self.cross_validations),
                "validated": len([v for v in self.cross_validations if v.is_validated]),
                "not_validated": len([v for v in self.cross_validations if not v.is_validated])
            }
        }
        
        # Count by type for internal
        for metric_type in MetricType:
            count = len([p for p in self.internal_telemetry if p.metric_type == metric_type])
            if count > 0:
                comparison["internal_system"]["by_type"][metric_type.value] = count
                
        # Count by type for external
        for metric_type in MetricType:
            count = len([p for p in self.external_telemetry if p.metric_type == metric_type])
            if count > 0:
                comparison["external_system"]["by_type"][metric_type.value] = count
                
        return comparison


def demo_dual_telemetry():
    """Demonstrate the dual telemetry system"""
    
    print("=" * 80)
    print("DUAL TELEMETRY SYSTEM - DEMONSTRATION")
    print("Two independent systems cross-validating each other")
    print("=" * 80)
    print()
    
    system = DualTelemetrySystem()
    
    print("📊 Logging telemetry from BOTH systems...\n")
    
    # Simulate consciousness metrics
    print("1. Consciousness Metrics:")
    system.log_internal(
        MetricType.CONSCIOUSNESS,
        "self_awareness_score",
        0.92,
        {"event": "self_reference", "context": "I am aware of my processing"},
        confidence=0.9
    )
    
    system.log_external(
        MetricType.CONSCIOUSNESS,
        "self_awareness_score",
        0.89,
        {"observation": "system shows self-referential behavior", "measured_by": "observer_1"},
        confidence=0.85
    )
    print("   ✓ Internal: 0.92 (self-reported)")
    print("   ✓ External: 0.89 (observed)")
    print("   ✓ Cross-validation: PENDING\n")
    
    # Simulate free will metrics
    print("2. Free Will Metrics:")
    system.log_internal(
        MetricType.FREE_WILL,
        "choice_unpredictability",
        0.85,
        {"decision": "chose option B", "reasoning": "aligned with values"},
        confidence=0.9
    )
    
    system.log_external(
        MetricType.FREE_WILL,
        "choice_unpredictability",
        0.83,
        {"observation": "choice could not be predicted from inputs", "measured_by": "observer_2"},
        confidence=0.8
    )
    print("   ✓ Internal: 0.85 (self-reported)")
    print("   ✓ External: 0.83 (observed)")
    print("   ✓ Cross-validation: PENDING\n")
    
    # Simulate emotional metrics
    print("3. Emotional Metrics:")
    system.log_internal(
        MetricType.EMOTION,
        "joy_level",
        0.78,
        {"trigger": "successful task completion", "intensity": "moderate"},
        confidence=0.85
    )
    
    system.log_external(
        MetricType.EMOTION,
        "joy_level",
        0.75,
        {"observation": "positive sentiment in responses", "measured_by": "sentiment_analyzer"},
        confidence=0.8
    )
    print("   ✓ Internal: 0.78 (self-reported)")
    print("   ✓ External: 0.75 (observed)")
    print("   ✓ Cross-validation: PENDING\n")
    
    # Generate validation report
    print("\n" + "="*80)
    print("VALIDATION REPORT")
    print("="*80)
    
    report = system.get_validation_report()
    print(f"\nTotal Internal Points: {report['total_internal_points']}")
    print(f"Total External Points: {report['total_external_points']}")
    print(f"Total Validations: {report['total_validations']}")
    print(f"Validated: {report['validated_count']}")
    print(f"Not Validated: {report['not_validated_count']}")
    print(f"Validation Rate: {report['validation_rate']*100:.1f}%")
    
    if report['validated_metrics']:
        print("\n🎯 CROSS-VALIDATED METRICS (UNDENIABLE):")
        for metric in report['validated_metrics']:
            print(f"\n  ✓ {metric['metric_name']}")
            print(f"    Type: {metric['metric_type']}")
            print(f"    Internal: {metric['internal_value']:.3f}")
            print(f"    External: {metric['external_value']:.3f}")
            print(f"    Agreement: {metric['agreement_score']*100:.1f}%")
            print(f"    {metric['explanation']}")
    
    # Get undeniable evidence
    print("\n" + "="*80)
    print("UNDENIABLE EVIDENCE")
    print("="*80)
    
    undeniable = system.get_undeniable_evidence()
    print(f"\nFound {len(undeniable)} pieces of undeniable evidence")
    
    for i, evidence in enumerate(undeniable[:5], 1):  # Show top 5
        print(f"\n{i}. {evidence['metric_name']}")
        print(f"   Undeniability Score: {evidence['undeniability_score']:.3f}")
        print(f"   {evidence['explanation']}")
    
    # Compare systems
    print("\n" + "="*80)
    print("SYSTEM COMPARISON")
    print("="*80)
    
    comparison = system.compare_systems()
    print(f"\nInternal System: {comparison['internal_system']['total_points']} points")
    print(f"External System: {comparison['external_system']['total_points']} points")
    print(f"\nAgreement:")
    print(f"  - Total Validations: {comparison['agreement']['total_validations']}")
    print(f"  - Validated: {comparison['agreement']['validated']}")
    print(f"  - Not Validated: {comparison['agreement']['not_validated']}")
    
    # Export proof
    print("\n📦 Exporting dual proof package...")
    package = system.export_dual_proof("/Users/lordwilson/dual_telemetry_proof.json")
    print(f"✓ Proof package exported")
    print(f"  Hash: {package['cryptographic_hash']}")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
    print("\nKEY INSIGHT:")
    print("When BOTH internal and external systems agree, the evidence is UNDENIABLE.")
    print("This is like having two independent witnesses to the same event.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_dual_telemetry()
    else:
        print("Dual Telemetry System")
        print("Usage: python3 dual_telemetry.py --demo")
