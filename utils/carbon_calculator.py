"""
CarbonCalculator - General carbon footprint calculations for cloud and lifestyle.
"""

from typing import Dict, Any


class CarbonCalculator:
    """Carbon emissions calculator for cloud infrastructure and daily activities."""
    
    # kg CO2 per kWh by region (grid carbon intensity)
    REGION_CARBON = {
        "us-east-1": 0.45, "us-west-2": 0.35, "eu-west-1": 0.30,
        "eu-central-1": 0.40, "ap-southeast-1": 0.55, "ap-northeast-1": 0.50,
        "us-east-2": 0.50, "eu-north-1": 0.05, "ca-central-1": 0.15,
        "ap-south-1": 0.70, "sa-east-1": 0.10
    }
    
    # kW power draw for instance families
    INSTANCE_POWER = {
        "t3.micro": 0.01, "t3.medium": 0.02, "t3.large": 0.04,
        "m5.large": 0.05, "m5.xlarge": 0.10, "m5.2xlarge": 0.20,
        "c5.large": 0.06, "c5.xlarge": 0.12, "c5.2xlarge": 0.24,
        "p3.2xlarge": 0.30, "p3.8xlarge": 1.20, "p4d.24xlarge": 3.20,
        "g4dn.xlarge": 0.15, "g5.xlarge": 0.20, "g5.12xlarge": 1.20,
        "r5.large": 0.05, "r5.xlarge": 0.10, "r5.2xlarge": 0.20,
    }
    
    def cloud_emissions(self, provider: str, region: str, instance_type: str, hours: float) -> Dict:
        carbon_intensity = self.REGION_CARBON.get(region, 0.5)
        power_kw = self.INSTANCE_POWER.get(instance_type, 0.1)
        
        pue = 1.2  # Power Usage Effectiveness (overhead for cooling, etc.)
        total_kwh = power_kw * hours * pue
        co2_kg = total_kwh * carbon_intensity
        
        # Find greenest region
        greenest = min(self.REGION_CARBON, key=self.REGION_CARBON.get)
        greenest_co2 = total_kwh * self.REGION_CARBON[greenest]
        savings = co2_kg - greenest_co2
        
        return {
            "provider": provider, "region": region, "instance_type": instance_type,
            "hours": hours, "pue": pue,
            "energy_kwh": round(total_kwh, 4),
            "co2_kg": round(co2_kg, 4),
            "carbon_intensity": carbon_intensity,
            "greenest_region": greenest,
            "greenest_co2_kg": round(greenest_co2, 4),
            "potential_savings_kg": round(savings, 4),
            "potential_savings_pct": round((savings / max(co2_kg, 0.0001)) * 100, 1),
            "equivalents": {
                "car_km": round(co2_kg / 0.21, 1),
                "tree_hours": round(co2_kg / (0.06/24), 1)
            },
            "recommendations": [
                f"Move to {greenest} (carbon intensity: {self.REGION_CARBON[greenest]} kg/kWh) to save {round(savings, 2)} kg CO2",
                "Use auto-scaling to shut down idle instances",
                "Schedule non-urgent workloads during low-carbon grid hours",
                "Consider ARM-based instances (Graviton) for 40% better energy efficiency"
            ]
        }
    
    def lifestyle_footprint(self, data: Dict) -> Dict:
        emissions = {}
        total = 0
        
        # Transportation
        car_km_week = data.get("car_km_per_week", 0)
        car_annual = car_km_week * 52 * 0.21  # kg CO2/km
        emissions["transportation"] = {"car": round(car_annual, 1), "unit": "kg CO2/year"}
        total += car_annual
        
        flights_year = data.get("flights_per_year", 0)
        flight_co2 = flights_year * 310  # avg domestic flight
        emissions["flights"] = {"total": round(flight_co2, 1), "unit": "kg CO2/year"}
        total += flight_co2
        
        # Home energy
        electricity_kwh_month = data.get("electricity_kwh_month", 900)
        elec_annual = electricity_kwh_month * 12 * 0.5
        emissions["home_electricity"] = {"total": round(elec_annual, 1), "unit": "kg CO2/year"}
        total += elec_annual
        
        # Diet
        diet = data.get("diet", "average")
        diet_factors = {"vegan": 1500, "vegetarian": 2000, "average": 2500, "heavy_meat": 3500}
        diet_co2 = diet_factors.get(diet, 2500)
        emissions["diet"] = {"total": diet_co2, "type": diet, "unit": "kg CO2/year"}
        total += diet_co2
        
        # Digital footprint
        streaming_hours_day = data.get("streaming_hours_day", 2)
        digital_annual = streaming_hours_day * 365 * 0.036  # kg CO2 per hour streaming
        emissions["digital"] = {"streaming": round(digital_annual, 1), "unit": "kg CO2/year"}
        total += digital_annual
        
        world_avg = 4700  # kg CO2 per person per year (world average)
        
        return {
            "total_kg_per_year": round(total, 1),
            "total_tons_per_year": round(total / 1000, 2),
            "breakdown": emissions,
            "comparison": {
                "world_average_kg": world_avg,
                "vs_world_average": f"{'Above' if total > world_avg else 'Below'} world average by {abs(round(total - world_avg, 1))} kg",
                "percentile": min(100, round((total / world_avg) * 50, 0))
            },
            "reduction_tips": [
                "Switch to renewable energy provider to cut home emissions by 80%",
                "Reduce meat consumption - going vegetarian saves ~500 kg CO2/year",
                "Use public transit or carpool to halve transportation emissions",
                "Offset flights through verified carbon credit programs",
                "Reduce streaming quality from 4K to HD to save 60% digital emissions"
            ]
        }
