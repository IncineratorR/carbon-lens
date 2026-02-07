"""
AIEmissionsEstimator - Estimates carbon emissions from AI model training and inference.
Based on published research data and energy consumption benchmarks.
"""

from typing import Dict, List, Any


class AIEmissionsEstimator:
    """Estimates CO2 emissions for AI/ML workloads."""
    
    # kWh per GPU-hour for different GPU types
    GPU_POWER = {
        "A100": 0.4, "H100": 0.7, "V100": 0.3, "T4": 0.07,
        "A10G": 0.15, "RTX 4090": 0.45, "RTX 3090": 0.35,
        "TPU v4": 0.2, "TPU v5": 0.25
    }
    
    # Estimated training costs in GPU-hours (approximate)
    MODEL_TRAINING_DATA = {
        "GPT-4": {"gpu_hours": 25000000, "gpu_type": "A100", "params": "1.8T", "co2_tons": 5000, "cost_usd": 100000000},
        "GPT-3.5": {"gpu_hours": 3500000, "gpu_type": "A100", "params": "175B", "co2_tons": 700, "cost_usd": 12000000},
        "LLaMA 3 70B": {"gpu_hours": 1700000, "gpu_type": "H100", "params": "70B", "co2_tons": 600, "cost_usd": 6000000},
        "LLaMA 2 70B": {"gpu_hours": 1700000, "gpu_type": "A100", "params": "70B", "co2_tons": 340, "cost_usd": 5000000},
        "Claude 3 Opus": {"gpu_hours": 15000000, "gpu_type": "A100", "params": "~2T", "co2_tons": 3000, "cost_usd": 50000000},
        "Gemini Ultra": {"gpu_hours": 20000000, "gpu_type": "TPU v4", "params": "~1.5T", "co2_tons": 2000, "cost_usd": 80000000},
        "Mistral 7B": {"gpu_hours": 50000, "gpu_type": "A100", "params": "7B", "co2_tons": 10, "cost_usd": 200000},
        "Stable Diffusion XL": {"gpu_hours": 200000, "gpu_type": "A100", "params": "6.6B", "co2_tons": 40, "cost_usd": 800000},
        "BERT Base": {"gpu_hours": 1500, "gpu_type": "V100", "params": "110M", "co2_tons": 0.3, "cost_usd": 5000},
        "Custom Small (7B)": {"gpu_hours": 50000, "gpu_type": "A100", "params": "7B", "co2_tons": 10, "cost_usd": 200000},
        "Custom Medium (30B)": {"gpu_hours": 300000, "gpu_type": "A100", "params": "30B", "co2_tons": 60, "cost_usd": 1200000},
        "Custom Large (70B+)": {"gpu_hours": 1500000, "gpu_type": "H100", "params": "70B+", "co2_tons": 500, "cost_usd": 5000000},
    }
    
    # kWh per 1000 inference requests
    INFERENCE_COSTS = {
        "GPT-4": 0.05, "GPT-3.5": 0.005, "LLaMA 3 70B": 0.03,
        "LLaMA 2 70B": 0.03, "Claude 3 Opus": 0.04, "Gemini Ultra": 0.04,
        "Mistral 7B": 0.003, "Stable Diffusion XL": 0.08,
        "BERT Base": 0.001, "Custom Small (7B)": 0.003,
        "Custom Medium (30B)": 0.015, "Custom Large (70B+)": 0.03
    }
    
    # US average grid carbon intensity: ~0.5 kg CO2/kWh
    CARBON_INTENSITY = 0.5  # kg CO2 per kWh
    
    def estimate(self, model: str, task: str, hours: float, gpu_count: int) -> Dict:
        if task == "training":
            return self._estimate_training(model, hours, gpu_count)
        else:
            return self._estimate_inference(model, hours)
    
    def _estimate_training(self, model: str, hours: float, gpu_count: int) -> Dict:
        model_data = self.MODEL_TRAINING_DATA.get(model, self.MODEL_TRAINING_DATA["Custom Small (7B)"])
        gpu_type = model_data["gpu_type"]
        power_per_gpu = self.GPU_POWER.get(gpu_type, 0.4)
        
        total_kwh = power_per_gpu * gpu_count * hours
        co2_kg = total_kwh * self.CARBON_INTENSITY
        
        # Equivalents
        car_km = co2_kg / 0.21  # avg car emits ~0.21 kg/km
        tree_days = co2_kg / 0.06  # tree absorbs ~0.06 kg/day
        flights_ny_sf = co2_kg / 310  # ~310 kg CO2 per flight
        
        return {
            "model": model, "task": "training", "gpu_type": gpu_type,
            "gpu_count": gpu_count, "hours": hours,
            "energy_kwh": round(total_kwh, 2),
            "co2_kg": round(co2_kg, 2),
            "equivalents": {
                "car_km": round(car_km, 1),
                "tree_absorption_days": round(tree_days, 1),
                "ny_sf_flights": round(flights_ny_sf, 2)
            },
            "full_training_estimate": model_data,
            "tips": [
                "Use spot/preemptible instances to reduce cost and idle energy waste",
                f"Training in low-carbon regions can reduce emissions by up to 70%",
                "Consider knowledge distillation to create smaller, efficient models",
                "Use mixed precision (FP16/BF16) training to reduce compute by ~50%"
            ]
        }
    
    def _estimate_inference(self, model: str, hours: float) -> Dict:
        kwh_per_1k = self.INFERENCE_COSTS.get(model, 0.01)
        requests_per_hour = 1000  # assume moderate usage
        total_requests = requests_per_hour * hours
        total_kwh = (total_requests / 1000) * kwh_per_1k
        co2_kg = total_kwh * self.CARBON_INTENSITY
        
        return {
            "model": model, "task": "inference", "hours": hours,
            "estimated_requests": total_requests,
            "energy_kwh": round(total_kwh, 4),
            "co2_kg": round(co2_kg, 4),
            "co2_per_request_mg": round((co2_kg * 1000000) / max(total_requests, 1), 2),
            "equivalents": {
                "smartphone_charges": round(total_kwh / 0.012, 1),
                "google_searches": round(total_kwh / 0.0003, 0)
            },
            "tips": [
                "Use smaller models when possible (7B vs 70B saves 10x energy)",
                "Implement request batching to improve GPU utilization",
                "Cache common responses to avoid redundant inference",
                "Consider model quantization (INT8/INT4) for 2-4x efficiency"
            ]
        }
    
    def compare_models(self, models: List[str]) -> Dict:
        results = []
        for m in models:
            if m in self.MODEL_TRAINING_DATA:
                data = self.MODEL_TRAINING_DATA[m]
                inference_kwh = self.INFERENCE_COSTS.get(m, 0.01)
                results.append({
                    "model": m, "params": data["params"],
                    "training_co2_tons": data["co2_tons"],
                    "training_cost_usd": data["cost_usd"],
                    "inference_kwh_per_1k": inference_kwh,
                    "inference_co2_per_1k_g": round(inference_kwh * self.CARBON_INTENSITY * 1000, 2)
                })
        
        results.sort(key=lambda x: x["training_co2_tons"])
        return {"comparison": results, "greenest": results[0]["model"] if results else None}
