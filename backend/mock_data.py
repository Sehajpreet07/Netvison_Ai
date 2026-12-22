import random
import time
import math

class MockDataGenerator:
    def __init__(self):
        import itertools
        self._ids = itertools.count(1)
        self.start_time = time.time()
        self.base_traffic = 500
        
    def get_live_traffic(self, count=20):
        """Generates realistic looking fluctuating network traffic over time."""
        current_time = time.time()
        data = []
        
        for i in range(count):
            t = current_time - (count - i) * 2  # 2 seconds interval
            
            # Create a realistic sine wave pattern with some random noise and occasional spikes
            base = self.base_traffic + math.sin(t / 10) * 200
            noise = random.uniform(-50, 50)
            
            # 5% chance of a sudden traffic spike (simulating an attack or burst)
            spike = random.uniform(300, 800) if random.random() < 0.05 else 0
            
            packets = max(0, int(base + noise + spike))
            bytes_transferred = packets * random.uniform(64, 1500) / 1024 # KB
            
            # Format time string HH:MM:SS
            time_str = time.strftime('%H:%M:%S', time.localtime(t))
            
            data.append({
                "time": time_str,
                "packets": packets,
                "bytes_kb": round(bytes_transferred, 2)
            })
            
        return data

    def get_attack_distribution(self):
        """Generates fluctuating attack distribution data."""
        # Base distribution typical of CICIDS2017
        base_dist = {
            "Benign": 80,
            "DoS": 8,
            "PortScan": 5,
            "DDoS": 4,
            "Brute Force": 1,
            "Web Attack": 1,
            "Botnet": 0.5,
            "Infiltration": 0.5
        }
        
        # Add some random jitter so the pie chart slightly changes over time
        distribution = []
        for name, value in base_dist.items():
            jitter = value * random.uniform(-0.1, 0.1)
            final_val = max(0.1, value + jitter)
            distribution.append({
                "name": name,
                "value": round(final_val, 1)
            })
            
        # Sort by value descending
        distribution.sort(key=lambda x: x["value"], reverse=True)
        return distribution
        
    def get_system_stats(self):
        """Generates overall system statistics."""
        return {
            "total_flows": random.randint(2800000, 2900000),
            "threats_blocked": random.randint(450000, 500000),
            "active_connections": random.randint(1200, 3500),
            "model_accuracy": 99.82,
            "system_load": f"{random.uniform(15.0, 45.0):.1f}%"
        }

    def get_live_attacks(self, count=5):
        """Generates real-time attack feed with GeoIP simulation."""
        countries = [
            {"name": "China", "flag": "🇨🇳", "coordinates": [104.1954, 35.8617]},
            {"name": "Russia", "flag": "🇷🇺", "coordinates": [105.3188, 61.5240]},
            {"name": "United States", "flag": "🇺🇸", "coordinates": [-95.7129, 37.0902]},
            {"name": "Brazil", "flag": "🇧🇷", "coordinates": [-51.9253, -14.2350]},
            {"name": "Germany", "flag": "🇩🇪", "coordinates": [10.4515, 51.1657]},
            {"name": "India", "flag": "🇮🇳", "coordinates": [78.9629, 20.5937]},
            {"name": "North Korea", "flag": "🇰🇵", "coordinates": [127.5101, 40.3399]},
            {"name": "Iran", "flag": "🇮🇷", "coordinates": [53.6880, 32.4279]},
            {"name": "South Korea", "flag": "🇰🇷", "coordinates": [127.7669, 35.9078]}
        ]
        
        attack_types = ["DoS", "DDoS", "PortScan", "Brute Force", "Web Attack", "Botnet"]
        severities = ["High", "Critical", "Medium"]
        
        attacks = []
        for _ in range(count):
            country = random.choice(countries)
            # Generate random fake IP
            ip = f"{random.randint(1, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
            
            attacks.append({
                "id": next(self._ids),
                "timestamp": time.strftime('%H:%M:%S', time.localtime()),
                "country": country["name"],
                "flag": country["flag"],
                "coordinates": country["coordinates"],
                "ip": ip,
                "type": random.choice(attack_types),
                "severity": random.choice(severities)
            })
            
        return attacks

mock_generator = MockDataGenerator()
